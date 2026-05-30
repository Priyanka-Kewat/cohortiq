-- ====================================================================
--  CohortIQ — DuckDB warehouse schema
-- --------------------------------------------------------------------
--  Goal: support unsupervised cohort segmentation of OULAD learners.
--  Where EduPulse needs a labelled prediction view, CohortIQ needs a
--  behaviour-profile view that is rich along the engagement axes used
--  by KMeans / hierarchical clustering. The schema below is therefore
--  shaped around the v_student_profiles view at the bottom.
-- ====================================================================

DROP VIEW  IF EXISTS v_cohort_summary;
DROP VIEW  IF EXISTS v_engagement_timeline;
DROP VIEW  IF EXISTS v_student_profiles;
DROP TABLE IF EXISTS fact_engagement;
DROP TABLE IF EXISTS fact_assessment;
DROP TABLE IF EXISTS fact_enrollment;
DROP TABLE IF EXISTS dim_student;
DROP TABLE IF EXISTS dim_course;
DROP TABLE IF EXISTS dim_activity;
DROP TABLE IF EXISTS dim_assessment;

-- --------------------------------------------------------------- dims

CREATE TABLE dim_course (
    code_module                 VARCHAR  NOT NULL,
    code_presentation           VARCHAR  NOT NULL,
    module_presentation_length  INTEGER,
    PRIMARY KEY (code_module, code_presentation)
);

CREATE TABLE dim_student (
    id_student            INTEGER  NOT NULL,
    code_module           VARCHAR  NOT NULL,
    code_presentation     VARCHAR  NOT NULL,
    gender                VARCHAR,
    region                VARCHAR,
    highest_education     VARCHAR,
    imd_band              VARCHAR,
    age_band              VARCHAR,
    disability            VARCHAR,
    num_of_prev_attempts  INTEGER,
    studied_credits       INTEGER,
    PRIMARY KEY (id_student, code_module, code_presentation)
);

CREATE TABLE dim_activity (
    id_site            INTEGER  NOT NULL,
    code_module        VARCHAR  NOT NULL,
    code_presentation  VARCHAR  NOT NULL,
    activity_type      VARCHAR,
    week_from          INTEGER,
    week_to            INTEGER,
    PRIMARY KEY (id_site)
);

CREATE TABLE dim_assessment (
    id_assessment      INTEGER  NOT NULL,
    code_module        VARCHAR  NOT NULL,
    code_presentation  VARCHAR  NOT NULL,
    assessment_type    VARCHAR,
    date               INTEGER,
    weight             DOUBLE,
    PRIMARY KEY (id_assessment)
);

-- --------------------------------------------------------------- facts

CREATE TABLE fact_engagement (
    id_student         INTEGER  NOT NULL,
    code_module        VARCHAR  NOT NULL,
    code_presentation  VARCHAR  NOT NULL,
    id_site            INTEGER  NOT NULL,
    date               INTEGER  NOT NULL,
    sum_click          INTEGER  NOT NULL
);

CREATE TABLE fact_assessment (
    id_student         INTEGER  NOT NULL,
    id_assessment      INTEGER  NOT NULL,
    code_module        VARCHAR  NOT NULL,
    code_presentation  VARCHAR  NOT NULL,
    date_submitted     INTEGER,
    is_banked          TINYINT,
    score              DOUBLE
);

CREATE TABLE fact_enrollment (
    id_student            INTEGER  NOT NULL,
    code_module           VARCHAR  NOT NULL,
    code_presentation     VARCHAR  NOT NULL,
    date_registration     INTEGER,
    date_unregistration   INTEGER,
    final_result          VARCHAR,
    is_withdrawn          BOOLEAN,
    is_passed             BOOLEAN
);

-- ===================================================================
--  Analytical views — these power the dashboard pages.
-- ===================================================================

CREATE VIEW v_engagement_timeline AS
SELECT
    code_module,
    code_presentation,
    date,
    COUNT(DISTINCT id_student) AS distinct_active_learners,
    SUM(sum_click)::BIGINT     AS total_clicks
FROM fact_engagement
GROUP BY code_module, code_presentation, date;

CREATE VIEW v_cohort_summary AS
SELECT
    e.code_module,
    e.code_presentation,
    COUNT(*) AS enrollments,
    SUM(CASE WHEN e.is_passed    THEN 1 ELSE 0 END) AS pass_count,
    SUM(CASE WHEN e.is_withdrawn THEN 1 ELSE 0 END) AS withdrawal_count,
    ROUND(100.0 * AVG(CASE WHEN e.is_passed    THEN 1 ELSE 0 END), 2) AS pass_rate_pct,
    ROUND(100.0 * AVG(CASE WHEN e.is_withdrawn THEN 1 ELSE 0 END), 2) AS withdrawal_rate_pct
FROM fact_enrollment e
GROUP BY e.code_module, e.code_presentation;

-- -------------------------------------------------------------------
--  v_student_profiles — feature matrix that drives KMeans segmentation.
--
--  Crucial design point: the features are *behavioural shape* features,
--  not predictive-signal features. We want clusters to separate learner
--  archetypes (consistent / spiky / late / disengaged) rather than to
--  predict a label. The full course window is used (-30 .. 270), in
--  contrast to a prediction model that would cap the window at day 30.
-- -------------------------------------------------------------------
CREATE VIEW v_student_profiles AS
WITH per_student_day AS (
    SELECT
        id_student, code_module, code_presentation, date,
        SUM(sum_click) AS clicks_today
    FROM fact_engagement
    WHERE date BETWEEN -30 AND 270
    GROUP BY id_student, code_module, code_presentation, date
),
content_mix AS (
    SELECT
        fe.id_student, fe.code_module, fe.code_presentation,
        SUM(CASE WHEN a.activity_type IN ('quiz', 'oucontent', 'subpage')
                 THEN fe.sum_click ELSE 0 END) AS clicks_content,
        SUM(CASE WHEN a.activity_type IN ('forumng', 'ouwiki', 'oucollaborate')
                 THEN fe.sum_click ELSE 0 END) AS clicks_social,
        SUM(CASE WHEN a.activity_type IN ('resource', 'url', 'glossary',
                                          'externalquiz', 'page')
                 THEN fe.sum_click ELSE 0 END) AS clicks_reference,
        COUNT(DISTINCT a.activity_type) AS content_types_used
    FROM fact_engagement fe
    LEFT JOIN dim_activity a USING (id_site)
    WHERE fe.date BETWEEN -30 AND 270
    GROUP BY fe.id_student, fe.code_module, fe.code_presentation
),
shape AS (
    SELECT
        id_student, code_module, code_presentation,
        SUM(clicks_today)::BIGINT           AS total_clicks,
        COUNT(*)                            AS active_days,
        AVG(clicks_today)                   AS mean_daily_clicks,
        -- DuckDB ≥ 0.6 supports STDDEV_POP
        COALESCE(STDDEV_POP(clicks_today),0)        AS std_daily_clicks,
        MIN(date)                           AS first_active_day,
        MAX(date)                           AS last_active_day,
        MAX(date) - MIN(date)               AS engagement_span_days
    FROM per_student_day
    GROUP BY id_student, code_module, code_presentation
),
grades AS (
    SELECT
        id_student, code_module, code_presentation,
        AVG(score)              AS mean_assessment_score,
        COUNT(*)                AS submissions
    FROM fact_assessment
    GROUP BY id_student, code_module, code_presentation
)
SELECT
    s.id_student,
    s.code_module,
    s.code_presentation,
    s.gender, s.region, s.age_band, s.imd_band,
    s.highest_education, s.disability,
    s.num_of_prev_attempts, s.studied_credits,
    e.final_result,
    e.is_withdrawn, e.is_passed,
    COALESCE(shape.total_clicks,        0)  AS total_clicks,
    COALESCE(shape.active_days,         0)  AS active_days,
    COALESCE(shape.mean_daily_clicks,   0)  AS mean_daily_clicks,
    COALESCE(shape.std_daily_clicks,    0)  AS std_daily_clicks,
    COALESCE(shape.engagement_span_days,0)  AS engagement_span_days,
    COALESCE(shape.first_active_day, 999)   AS first_active_day,
    COALESCE(shape.last_active_day, -999)   AS last_active_day,
    COALESCE(content_mix.clicks_content,    0) AS clicks_content,
    COALESCE(content_mix.clicks_social,     0) AS clicks_social,
    COALESCE(content_mix.clicks_reference,  0) AS clicks_reference,
    COALESCE(content_mix.content_types_used,0) AS content_types_used,
    COALESCE(grades.mean_assessment_score,  0) AS mean_assessment_score,
    COALESCE(grades.submissions,            0) AS submissions
FROM dim_student s
JOIN fact_enrollment e
    USING (id_student, code_module, code_presentation)
LEFT JOIN shape
    USING (id_student, code_module, code_presentation)
LEFT JOIN content_mix
    USING (id_student, code_module, code_presentation)
LEFT JOIN grades
    USING (id_student, code_module, code_presentation);

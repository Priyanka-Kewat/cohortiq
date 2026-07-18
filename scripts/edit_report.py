"""First-pass docx editor for CohortIQ_Report.

Reads "Project Report Template.docx" and produces "CohortIQ_Report.docx" with:
  * Margins fixed to 1" all around
  * Times New Roman, 12 pt, 1.5 line spacing
  * Heading 1 = 16 pt bold; Heading 2 = 14 pt bold
  * Chapter 4 heading promoted from Normal → Heading 1
  * Chapter 5 typo "Implémentation" → "Implementation"
  * Declaration paragraphs filled with Priyanka's details
  * Acknowledgement drafted
  * Abstract drafted (≈240 words, uses real KMeans/silhouette metrics)
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "Project Report Template.docx"
DST = ROOT / "CohortIQ_Report.docx"

# ----------------------------------------------------------- inputs

STUDENT_NAME = "Priyanka Kewat"
ENROLLMENT = "O24MCA112386"
PROJECT_TITLE = (
    "CohortIQ: A Behavioural Cohort Segmentation Platform "
    "for Online Learning Analytics"
)
ACADEMIC_YEAR = "2025–2026"
SUPERVISOR = "Vikas Kumar, Senior Mentor"
PLACE = "Hyderabad, Telangana"
PROGRAM = "Master of Computer Applications (Online)"
INSTITUTION = "Chandigarh University (CU Online), Chandigarh"

# ----------------------------------------------------------- helpers


def set_font_everywhere(rPr_element, font_name: str) -> None:
    rFonts = rPr_element.find(qn("w:rFonts"))
    if rFonts is None:
        from docx.oxml import OxmlElement

        rFonts = OxmlElement("w:rFonts")
        rPr_element.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), font_name)


def force_style_font(style, font_name: str = "Times New Roman") -> None:
    style.font.name = font_name
    rPr = style.element.find(qn("w:rPr"))
    if rPr is None:
        from docx.oxml import OxmlElement

        rPr = OxmlElement("w:rPr")
        style.element.append(rPr)
    set_font_everywhere(rPr, font_name)


def replace_paragraph_text(p, new_text: str) -> None:
    if not p.runs:
        p.add_run(new_text)
        return
    first = p.runs[0]
    first.text = new_text
    for r in p.runs[1:]:
        r.text = ""


# ----------------------------------------------------------- run


def main() -> None:
    doc = Document(str(SRC))

    # 1. margins
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # 2. base font + spacing
    for style_name in ("Normal", "Heading 1", "Heading 2", "Heading 3",
                       "Title", "Subtitle", "List Paragraph", "Normal (Web)"):
        if style_name in doc.styles:
            force_style_font(doc.styles[style_name])

    normal = doc.styles["Normal"]
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE

    doc.styles["Heading 1"].font.size = Pt(16)
    doc.styles["Heading 1"].font.bold = True
    doc.styles["Heading 2"].font.size = Pt(14)
    doc.styles["Heading 2"].font.bold = True

    # 3. fix template bugs
    for p in doc.paragraphs:
        if p.text.strip().lower().startswith("chapter 4: system design"):
            p.style = doc.styles["Heading 1"]
            break
    for p in doc.paragraphs:
        if "Implémentation" in p.text:
            replace_paragraph_text(
                p, p.text.replace("Implémentation", "Implementation")
            )

    # 4. Declaration
    declaration_lines = {
        "I, ____________________, hereby solemnly declare":
            f"I, {STUDENT_NAME} (Enrollment No: {ENROLLMENT}), hereby "
            f"solemnly declare that the project report titled "
            f"“{PROJECT_TITLE}” submitted in partial fulfilment "
            f"of the requirements for the award of the degree of "
            f"{PROGRAM} at {INSTITUTION} is an original record of my "
            f"own work.",
        "This project has been carried out by me during the academic year":
            f"This project has been carried out by me during the academic "
            f"year {ACADEMIC_YEAR} under the supervision of {SUPERVISOR}.",
        "The work has not been submitted previously":
            "The work has not been submitted previously to any other "
            "university, institution, or examination body for the award of "
            "any degree, diploma, or other similar title.",
        "All sources of information used in this report":
            "All sources of information used in this report have been duly "
            "acknowledged and referenced in accordance with academic ethics.",
        "The data presented in this report":
            "The data presented in this report is authentic to the best of "
            "my knowledge and has not been fabricated or manipulated.",
        "I understand that if any part of this declaration":
            "I understand that if any part of this declaration is found to "
            "be false, my project may be rejected and disciplinary action "
            "may be initiated as per the rules of the university.",
        "Place: ____________________":
            f"Place: {PLACE}\nDate: ____________________",
        "Student Signature:":
            f"Student Signature: ____________________\n"
            f"Student Name: {STUDENT_NAME}\n"
            f"Enrollment No: {ENROLLMENT}",
    }
    for p in doc.paragraphs:
        for key, val in declaration_lines.items():
            if key in p.text:
                replace_paragraph_text(p, val)
                break

    # 5. Acknowledgement
    ack_text = (
        f"I take this opportunity to express my sincere gratitude to my "
        f"project guide {SUPERVISOR}, for the patient mentorship, technical "
        f"guidance, and constant encouragement provided throughout the "
        f"development of this project. His insights on rigorous evaluation, "
        f"interpretable analytics, and disciplined project execution "
        f"shaped both the scope and the quality of CohortIQ.\n\n"
        f"I extend my heartfelt thanks to the faculty members of the "
        f"Department of Computer Applications at {INSTITUTION}, whose "
        f"curriculum and timely guidance laid the foundation that made "
        f"this project possible. I am also grateful to the Open University, "
        f"United Kingdom, for releasing the OULAD dataset under the "
        f"Creative Commons CC BY 4.0 licence, which served as the "
        f"empirical backbone of this work.\n\n"
        f"Finally, I thank my family and friends for their unwavering "
        f"moral support during my MCA journey, and my peers for the "
        f"constructive discussions that helped sharpen many design "
        f"decisions in this report."
    )
    for i, p in enumerate(doc.paragraphs):
        if p.style.name == "Heading 1" and p.text.strip() == "Acknowledgement":
            next_p = doc.paragraphs[i + 1]
            replace_paragraph_text(next_p, ack_text)
            break

    # 6. Abstract — uses real KMeans + silhouette metrics
    abstract_text = (
        f"This project, titled “{PROJECT_TITLE}”, develops an "
        f"end-to-end Business Intelligence platform that segments online "
        f"learners into behavioural archetypes by unsupervised clustering "
        f"of their engagement profiles. Where conventional learning-"
        f"analytics tools either average across the population or score "
        f"individuals one-by-one, CohortIQ asks the in-between question: "
        f"what kinds of learners do we have, and how does each kind "
        f"behave? The system ingests the anonymised Open University "
        f"Learning Analytics Dataset (32,593 students, 22 course "
        f"presentations, more than ten million click events), cleans and "
        f"validates it through a reproducible Python pipeline, and loads "
        f"it into a DuckDB star-schema warehouse with a dedicated "
        f"behaviour-profile view. A scikit-learn KMeans clustering "
        f"pipeline then segments the population in a 13-feature "
        f"behavioural-shape space: the number of clusters is selected "
        f"automatically by sweeping K from two to ten and choosing the K "
        f"that maximises the silhouette score, which converged on K = 3 "
        f"with a silhouette score of 0.43. A Streamlit multi-page "
        f"dashboard, themed with gradient hero banners and cluster cards, "
        f"surfaces cluster sizes, outcome distributions, demographic "
        f"composition, a 2-D PCA embedding, and a per-cluster intervention "
        f"library. Development followed an iterative, milestone-based "
        f"methodology covering data collection, cleansing, warehouse "
        f"design, segmentation, dashboard development, and validation. "
        f"The complete solution is deployed free of cost on Streamlit "
        f"Community Cloud, providing administrators a single web "
        f"interface for archetype-level analytics and cohort-specific "
        f"intervention planning."
    )
    for i, p in enumerate(doc.paragraphs):
        if (p.style.name == "Heading 1"
                and p.text.strip().lower() == "abstract"
                and i > 25):
            placeholder = doc.paragraphs[i + 1]
            replace_paragraph_text(placeholder, abstract_text)
            try:
                following = doc.paragraphs[i + 2]
                if "Write content here" in following.text:
                    replace_paragraph_text(following, "")
            except IndexError:
                pass
            break

    doc.save(str(DST))
    print(f"wrote {DST}")
    print(f"paragraphs: {len(doc.paragraphs)}")


if __name__ == "__main__":
    main()

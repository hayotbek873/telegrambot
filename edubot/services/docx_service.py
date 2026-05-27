from docx import Document
from docx.shared import Pt, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import os
import tempfile


def create_document(
    title: str,
    subject: str,
    sections: list,
    conclusion: str,
    references: list,
    author_placeholder: str = "Talaba ismi",
) -> str:
    doc = Document()

    style = doc.styles["Normal"]
    font = style.font
    font.name = "Times New Roman"
    font.size = Pt(12)
    paragraph_format = style.paragraph_format
    paragraph_format.line_spacing = 1.5

    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(3)
        section.right_margin = Cm(1.5)

    for _ in range(6):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("O'ZBEKISTON RESPUBLIKASI")
    run.bold = True
    run.font.size = Pt(14)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("OLIY TA'LIM VAZIRLIGI")
    run.bold = True
    run.font.size = Pt(14)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"\n{subject.upper()}")
    run.bold = True
    run.font.size = Pt(14)

    for _ in range(3):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("MUSTAQIL ISH")
    run.bold = True
    run.font.size = Pt(16)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"\nMavzu: {title}")
    run.font.size = Pt(14)

    for _ in range(5):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run(f"Bajardi: {author_placeholder}")
    run.font.size = Pt(12)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run("Toshkent – 2025")
    run.font.size = Pt(12)

    doc.add_page_break()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("MUNDARIJA")
    run.bold = True
    run.font.size = Pt(14)

    doc.add_paragraph()

    toc_items = ["Kirish"] + [s["title"] for s in sections] + ["Xulosa", "Foydalanilgan adabiyotlar"]
    for item in toc_items:
        p = doc.add_paragraph()
        run = p.add_run(item)
        run.font.size = Pt(12)

    doc.add_page_break()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("KIRISH")
    run.bold = True
    run.font.size = Pt(14)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(sections[0]["content"] if sections else "")
    run.font.size = Pt(12)

    for section in sections[1:]:
        doc.add_paragraph()
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(section["title"].upper())
        run.bold = True
        run.font.size = Pt(14)

        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        run = p.add_run(section["content"])
        run.font.size = Pt(12)

    doc.add_page_break()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("XULOSA")
    run.bold = True
    run.font.size = Pt(14)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(conclusion)
    run.font.size = Pt(12)

    doc.add_page_break()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("FOYDALANILGAN ADABIYOTLAR")
    run.bold = True
    run.font.size = Pt(14)

    doc.add_paragraph()

    for ref in references:
        p = doc.add_paragraph()
        run = p.add_run(f"• {ref}")
        run.font.size = Pt(12)

    temp_dir = tempfile.gettempdir()
    file_path = os.path.join(temp_dir, f"document_{abs(hash(title + subject))}.docx")
    doc.save(file_path)
    return file_path


def create_test_document(questions: list, include_answers: bool = True) -> str:
    doc = Document()

    style = doc.styles["Normal"]
    font = style.font
    font.name = "Times New Roman"
    font.size = Pt(12)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("TEST MATERIALI")
    run.bold = True
    run.font.size = Pt(16)

    doc.add_paragraph()

    for i, q in enumerate(questions, 1):
        p = doc.add_paragraph()
        run = p.add_run(f"{i}. {q['question']}")
        run.bold = True
        run.font.size = Pt(12)

        for variant in q.get("variants", []):
            p = doc.add_paragraph()
            run = p.add_run(f"    {variant}")
            run.font.size = Pt(12)

        if include_answers and "answer" in q:
            p = doc.add_paragraph()
            run = p.add_run(f"   To'g'ri javob: {q['answer']}")
            run.bold = True
            run.font.size = Pt(12)
            run.font.color.rgb = None

        doc.add_paragraph()

    suffix = "_with_answers" if include_answers else "_without_answers"
    temp_dir = tempfile.gettempdir()
    file_path = os.path.join(temp_dir, f"test{suffix}_{abs(hash(str(questions)))}.docx")
    doc.save(file_path)
    return file_path


def create_referat_document(title: str, subject: str, sections: list, conclusion: str, references: list) -> str:
    doc = Document()

    style = doc.styles["Normal"]
    font = style.font
    font.name = "Times New Roman"
    font.size = Pt(12)
    style.paragraph_format.line_spacing = 1.5

    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(3)
        section.right_margin = Cm(1.5)

    for _ in range(6):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(subject.upper())
    run.bold = True
    run.font.size = Pt(14)

    for _ in range(3):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("REFERAT")
    run.bold = True
    run.font.size = Pt(16)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"\nMavzu: {title}")
    run.font.size = Pt(14)

    for _ in range(5):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run("Bajardi: Talaba ismi")
    run.font.size = Pt(12)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run("Toshkent – 2025")
    run.font.size = Pt(12)

    doc.add_page_break()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("MUNDARIJA")
    run.bold = True
    run.font.size = Pt(14)

    doc.add_paragraph()

    toc_items = ["Kirish"] + [s["title"] for s in sections] + ["Xulosa", "Foydalanilgan adabiyotlar"]
    for item in toc_items:
        p = doc.add_paragraph()
        run = p.add_run(item)
        run.font.size = Pt(12)

    doc.add_page_break()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("KIRISH")
    run.bold = True
    run.font.size = Pt(14)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(sections[0]["content"] if sections else "")
    run.font.size = Pt(12)

    for section in sections[1:]:
        doc.add_paragraph()
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(section["title"].upper())
        run.bold = True
        run.font.size = Pt(14)

        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        run = p.add_run(section["content"])
        run.font.size = Pt(12)

    doc.add_page_break()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("XULOSA")
    run.bold = True
    run.font.size = Pt(14)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(conclusion)
    run.font.size = Pt(12)

    doc.add_page_break()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("FOYDALANILGAN ADABIYOTLAR")
    run.bold = True
    run.font.size = Pt(14)

    doc.add_paragraph()

    for ref in references:
        p = doc.add_paragraph()
        run = p.add_run(f"• {ref}")
        run.font.size = Pt(12)

    temp_dir = tempfile.gettempdir()
    file_path = os.path.join(temp_dir, f"referat_{abs(hash(title + subject))}.docx")
    doc.save(file_path)
    return file_path

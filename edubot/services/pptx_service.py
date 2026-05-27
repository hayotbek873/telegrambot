from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
import os
import tempfile
from datetime import datetime


def create_presentation(topic: str, slides_data: list, style: str = "rasmiy") -> str:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    if style == "zamonaviy":
        bg_color = RGBColor(0x0D, 0x47, 0xA1)
        accent_color = RGBColor(0x00, 0xB4, 0xD8)
        text_color = RGBColor(0xFF, 0xFF, 0xFF)
    elif style == "oddiy":
        bg_color = RGBColor(0x2D, 0x2D, 0x2D)
        accent_color = RGBColor(0x4C, 0xAF, 0x50)
        text_color = RGBColor(0xFF, 0xFF, 0xFF)
    else:
        bg_color = RGBColor(0x1A, 0x3C, 0x6E)
        accent_color = RGBColor(0x2E, 0x86, 0xAB)
        text_color = RGBColor(0xFF, 0xFF, 0xFF)

    slide_layout = prs.slide_layouts[6]

    slide = prs.slides.add_slide(slide_layout)
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = bg_color

    left = Inches(1)
    top = Inches(2)
    width = Inches(11)
    height = Inches(1.5)
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = topic
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = text_color
    p.alignment = PP_ALIGN.CENTER

    left = Inches(1)
    top = Inches(4)
    width = Inches(11)
    height = Inches(1)
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = f"Tayyorlandi: {datetime.now().strftime('%Y-%m-%d')}"
    p.font.size = Pt(20)
    p.font.color.rgb = accent_color
    p.alignment = PP_ALIGN.CENTER

    for i, slide_data in enumerate(slides_data):
        slide = prs.slides.add_slide(slide_layout)
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = bg_color

        top_bar = slide.shapes.add_shape(
            1, Inches(0), Inches(0), prs.slide_width, Inches(0.8)
        )
        top_bar.fill.solid()
        top_bar.fill.fore_color.rgb = accent_color
        top_bar.line.fill.background()

        left = Inches(0.5)
        top = Inches(0.05)
        width = Inches(12)
        height = Inches(0.7)
        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = slide_data.get("title", f"Slide {i + 1}")
        p.font.size = Pt(32)
        p.font.bold = True
        p.font.color.rgb = text_color
        p.alignment = PP_ALIGN.LEFT

        left = Inches(0.8)
        top = Inches(1.2)
        width = Inches(11.5)
        height = Inches(5.5)
        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        tf.word_wrap = True

        for j, point in enumerate(slide_data.get("content", [])):
            if j == 0:
                p = tf.paragraphs[0]
            else:
                p = tf.add_paragraph()
            p.text = f"• {point}"
            p.font.size = Pt(22)
            p.font.color.rgb = text_color
            p.space_after = Pt(12)

    slide = prs.slides.add_slide(slide_layout)
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = bg_color

    left = Inches(1)
    top = Inches(2.5)
    width = Inches(11)
    height = Inches(2)
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "E'tiboringiz uchun rahmat!"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = text_color
    p.alignment = PP_ALIGN.CENTER

    left = Inches(1)
    top = Inches(4.5)
    width = Inches(11)
    height = Inches(1)
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = "Savol va takliflar bo'lsa, bog'laning"
    p.font.size = Pt(20)
    p.font.color.rgb = accent_color
    p.alignment = PP_ALIGN.CENTER

    temp_dir = tempfile.gettempdir()
    file_path = os.path.join(temp_dir, f"prezentatsiya_{abs(hash(topic))}.pptx")
    prs.save(file_path)
    return file_path

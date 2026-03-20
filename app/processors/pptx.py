from pathlib import Path
from pptx import Presentation
from pptx.util import Inches


def extract(path: Path) -> str:
    prs = Presentation(str(path))
    slide_texts = []
    for slide_num, slide in enumerate(prs.slides, 1):
        parts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    line = "".join(run.text for run in para.runs).strip()
                    if line:
                        parts.append(line)
        if parts:
            slide_texts.append(f"[Slide {slide_num}]\n" + "\n".join(parts))
    return "\n\n".join(slide_texts)

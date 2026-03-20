from pathlib import Path
import pytesseract
from PIL import Image

from app.config import TESSERACT_CMD


def extract(path: Path) -> str:
    # Point pytesseract at the portable binary if it exists
    import os
    if os.path.isfile(TESSERACT_CMD):
        pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

    image = Image.open(str(path))
    text = pytesseract.image_to_string(image)
    return text.strip()

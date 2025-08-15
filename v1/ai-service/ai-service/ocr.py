import io
import os
from typing import Tuple, List, Optional
import pdfplumber
from pdf2image import convert_from_bytes
from PIL import Image
import pytesseract

# Respect env var for Tesseract path (helpful on Windows)
TESS_CMD = os.environ.get("TESSERACT_CMD")
if TESS_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESS_CMD

def ocr_image_bytes(img_bytes: bytes) -> str:
    image = Image.open(io.BytesIO(img_bytes))
    return pytesseract.image_to_string(image)

def ocr_pdf_bytes(pdf_bytes: bytes, max_pages: int = 5, poppler_path: Optional[str] = None) -> Tuple[str, List[bytes]]:
    """Returns concatenated text + list of page preview images (PNG bytes)."""
    text_chunks = []
    page_previews: List[bytes] = []

    # 1) Try structured text (if PDF has a text layer)
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for i, page in enumerate(pdf.pages[:max_pages]):
                text_chunks.append(page.extract_text() or "")
    except Exception:
        # Ignore and fall back to OCR only
        pass

    # 2) OCR via rasterization (for scanned PDFs)
    try:
        images = convert_from_bytes(pdf_bytes, dpi=200, fmt="png",
                                    first_page=1, last_page=max_pages,
                                    poppler_path=poppler_path)
        for pil_img in images:
            buf = io.BytesIO()
            pil_img.save(buf, format="PNG")
            page_previews.append(buf.getvalue())
            text_chunks.append(pytesseract.image_to_string(pil_img))
    except Exception:
        # If Poppler isn't installed, we might still have text from pdfplumber
        pass

    text = "\n".join([t for t in text_chunks if t]).strip()
    return text, page_previews

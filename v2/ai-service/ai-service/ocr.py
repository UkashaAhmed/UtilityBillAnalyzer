import io, os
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
    text_chunks: List[str] = []
    previews: List[bytes] = []

    # text layer if available
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages[:max_pages]:
                text_chunks.append(page.extract_text() or "")
    except Exception:
        pass

    # OCR fallback via rasterization
    try:
        images = convert_from_bytes(
            pdf_bytes, dpi=200, fmt="png", first_page=1, last_page=max_pages,
            poppler_path=poppler_path
        )
        for img in images:
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            previews.append(buf.getvalue())
            text_chunks.append(pytesseract.image_to_string(img))
    except Exception:
        pass

    text = "\n".join([t for t in text_chunks if t]).strip()
    return text, previews

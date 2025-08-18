# main.py (Advanced service - robust to different extractor/summarizer signatures)
import os, json, inspect
from typing import Optional, Tuple, Any
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse

app = FastAPI(title="Utility Bill AI Service (Advanced)", version="0.4.3")

@app.get("/health")
def health():
    return {"ok": True, "service": "advanced"}

# ---- Adaptive loader helpers -------------------------------------------------
def _load_extractor():
    """
    Try common names from extractor.py. The extractor may return either:
      - fields
      - (fields, vendor)
    """
    try:
        from extractor import extract_fields as fx
        return fx
    except Exception:
        pass
    try:
        from extractor import extract_fields_advanced as fx
        return fx
    except Exception:
        pass
    try:
        from extractor import extract as fx
        return fx
    except Exception:
        pass
    raise ImportError("extractor.py must export one of: "
                      "extract_fields, extract_fields_advanced, extract")

def _load_summarizer():
    """
    Try common names from summarizer.py. The summarizer may accept:
      (fields, bill_type, region, household_size)
    or
      (fields, bill_type, region, household_size, vendor)
    """
    try:
        from summarizer import summarize as fs
        return fs
    except Exception:
        pass
    try:
        from summarizer import summarize_adv as fs
        return fs
    except Exception:
        pass
    try:
        from summarizer import summarize_advanced as fs
        return fs
    except Exception:
        pass
    try:
        from summarizer import build_summary as fs
        return fs
    except Exception:
        pass
    try:
        from summarizer import make_summary as fs
        return fs
    except Exception:
        pass
    try:
        from summarizer import generate_summary as fs
        return fs
    except Exception:
        pass
    raise ImportError("summarizer.py must export one of: "
                      "summarize, summarize_adv, summarize_advanced, build_summary, make_summary, generate_summary")

ADV_EXTRACT = _load_extractor()
ADV_SUMMARIZE = _load_summarizer()

def _call_summarizer(fn, *, fields: Any, bill_type: Optional[str], region: Optional[str],
                     household_size: Optional[int], vendor: Optional[str]) -> str:
    """Call summarizer with only the parameters it actually accepts."""
    sig = inspect.signature(fn).parameters
    kwargs = {}
    if "fields" in sig: kwargs["fields"] = fields
    if "bill_type" in sig: kwargs["bill_type"] = bill_type
    if "region" in sig: kwargs["region"] = region
    if "household_size" in sig: kwargs["household_size"] = household_size
    if "vendor" in sig: kwargs["vendor"] = vendor
    # Fallback for positional-only implementations (rare):
    if not kwargs and len(sig) >= 1:
        return fn(fields, bill_type, region, household_size, vendor)
    return fn(**kwargs)
# -----------------------------------------------------------------------------


@app.post("/analyze")
async def analyze(
    file: UploadFile = File(...),
    metadata: Optional[str] = Form(None)
):
    try:
        from ocr import ocr_image_bytes, ocr_pdf_bytes

        raw = await file.read()
        ct = (file.content_type or '').lower()
        name = file.filename or ''

        # OCR
        if 'pdf' in ct or name.lower().endswith('.pdf'):
            text, _ = ocr_pdf_bytes(raw, max_pages=5, poppler_path=os.environ.get('POPPLER_PATH'))
        else:
            text = ocr_image_bytes(raw)
        text = text or ""

        meta = json.loads(metadata) if metadata else {}

        # Extract -> fields (and maybe vendor)
        result = ADV_EXTRACT(text)
        vendor = None
        fields = result
        if isinstance(result, tuple):
            if len(result) >= 1: fields = result[0]
            if len(result) >= 2: vendor = result[1]

        # Summarize (pass vendor only if the function expects it)
        summary = _call_summarizer(
            ADV_SUMMARIZE,
            fields=fields,
            bill_type=meta.get("billType"),
            region=meta.get("region"),
            household_size=meta.get("householdSize"),
            vendor=vendor
        )

        return {
            "success": True,
            "fields": fields.model_dump() if hasattr(fields, "model_dump") else getattr(fields, "dict", lambda: fields)(),
            "summary": summary,
            "diagnostics": {
                "mode": "advanced",
                "vendor": vendor or "unknown",
                "filename": name,
                "contentType": ct,
                "textChars": str(len(text)),
            },
        }

    except Exception as e:
        return JSONResponse(status_code=500, content={"success": False, "error": str(e)})

# main.py (lazy imports to avoid import-time failures)
import os, json
from typing import Optional
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse

app = FastAPI(title="Utility Bill AI Service", version="0.1.0")

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/analyze")
async def analyze(
    file: UploadFile = File(...),
    metadata: Optional[str] = Form(None)
):
    try:
        from ocr import ocr_image_bytes, ocr_pdf_bytes
        from extractor import extract_fields
        from summarizer import summarize

        raw = await file.read()
        content_type = (file.content_type or '').lower()
        name = file.filename or ''

        if 'pdf' in content_type or name.lower().endswith('.pdf'):
            text, _ = ocr_pdf_bytes(raw, max_pages=5, poppler_path=os.environ.get('POPPLER_PATH'))
        else:
            text = ocr_image_bytes(raw)

        fields = extract_fields(text or '')

        meta_obj = json.loads(metadata) if metadata else {}
        summary = summarize(
            fields=fields,
            bill_type=meta_obj.get("billType"),
            region=meta_obj.get("region"),
            household_size=meta_obj.get("householdSize"),
        )

        return {
            "success": True,
            "fields": fields.model_dump() if hasattr(fields, "model_dump") else fields.dict(),
            "summary": summary,
            "diagnostics": {
                "filename": name,
                "contentType": content_type,
                "textChars": str(len(text or "")),
            },
        }
    except Exception as e:
        return JSONResponse(status_code=500, content={"success": False, "error": str(e)})

# Utility Bill AI Service (FastAPI)

OCR + extraction + summary for utility bills (PDF/images).

## 1) Prereqs
- Python 3.11
- **Tesseract OCR** installed
- **Poppler** installed (for PDF rasterization)
  - Windows: set env vars if not on PATH
    - `TESSERACT_CMD=C:\\Program Files\\Tesseract-OCR\\tesseract.exe`
    - `POPPLER_PATH=C:\\poppler\\Library\\bin`

## 2) Setup
```bash
python -m venv .venv
# Windows: .\.venv\Scripts\activate
# mac/linux: source .venv/bin/activate
pip install -r requirements.txt
```

## 3) Run
```bash
uvicorn main:app --reload --port 8000
```

## 4) Test
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@./sample-utility-bill.pdf" \
  -F 'metadata={"customerId":"12345","billType":"electricity","region":"VA","householdSize":4}'
```

If you get empty text, check Tesseract/Poppler installation and env vars.

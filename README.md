# Utility Bill Analyzer

Upload a utility bill (PDF/image), parse it with AI, and get a clear breakdown plus actionable savings tips. The app ships with **two AI parsers** and lets the user pick **Basic** (fast, generic) or **Advanced** (vendor-aware) from the UI.


## 📦 Components (4 pieces)

1) **Frontend (React)**
   - Upload UI + “Analysis Mode” selector (`basic` or `advanced`)
   - Sends `multipart/form-data` to the backend: the bill file and a `metadata` JSON string

2) **Backend (Spring Boot)**
   - Receives uploads at `POST /api/bills/upload`
   - Saves the file, then **routes to the correct AI service** based on `metadata.analysisMode`
   - Returns the AI result (summary + extracted fields + diagnostics) to the frontend

3) **AI Service – Advanced (FastAPI, port `8015`)**
   - Vendor-aware extraction and richer recommendations
   - Endpoint: `POST /analyze`

4) **AI Service – Basic (FastAPI, port `8025`)**
   - Generic extraction + generic tips
   - Endpoint: `POST /analyze`


## 🛠 Tech Stack

- **Frontend:** React, Vite, Axios  
- **Backend:** Spring Boot (Web MVC + WebClient), Java 17+  
- **AI:** FastAPI + Uvicorn, pdfplumber, pdf2image, Pillow, pytesseract (Tesseract OCR recommended), python-multipart  
- **Build/Tools:** Maven, Node 18+, npm/yarn, Python 3.10+ (3.11 recommended)


## 🗺 Architecture

<pre>
[React UI]
   |
   | POST /api/bills/upload  (multipart: file + metadata JSON incl. analysisMode)
[Spring Boot Backend :8080]
   |
   | (analysisMode === "advanced") -> http://127.0.0.1:8015/analyze
   | (analysisMode === "basic")    -> http://127.0.0.1:8025/analyze
[AI Advanced :8015]            [AI Basic :8025]
(FastAPI, vendor-aware)        (FastAPI, generic)
</pre>

Example backend → frontend response:
```json
{
  "billId": "uuid",
  "fileName": "aug_bill.pdf",
  "sizeBytes": 12345,
  "storedPath": "C:/.../uploads/169..._aug_bill.pdf",
  "uploadedAt": "2025-08-18T12:34:56Z",
  "analysis": {
    "success": true,
    "fields": {
      "billingPeriodStart": "2025-07-01",
      "billingPeriodEnd": "2025-07-31",
      "totalUsage": "1004",
      "usageUnit": "kWh",
      "amountDue": "$158.61",
      "dueDate": "2025-09-02",
      "lineItems": [{ "name": "Generation", "amount": "$59.65" }],
      "rawTextSample": "..."
    },
    "summary": "Billing period ... Recommendations: ...",
    "diagnostics": {
      "mode": "advanced",
      "vendor": "dominion_energy",
      "filename": "aug_bill.pdf",
      "contentType": "application/pdf",
      "textChars": "12345"
    }
  }
}
```

## ⚙️ Configuration

Backend (backend/src/main/resources/application.properties)
```
# AI service base URLs (match your running ports)
ai.basic.base-url=http://127.0.0.1:8025
ai.advanced.base-url=http://127.0.0.1:8015

spring.servlet.multipart.max-file-size=20MB
spring.servlet.multipart.max-request-size=20MB
server.port=8080
```

Frontend (frontend/.env)
```
VITE_API_BASE_URL=http://localhost:8080

```

## 🧾 API Contracts
### Backend

**POST** `/api/bills/upload`
- Content-Type: `multipart/form-data`
- Parts:
  - `file`: PDF/image
  - `metadata`: JSON string (must include "analysisMode": "basic" | "advanced")
- Response:
```json
{
  "billId": "uuid",
  "fileName": "aug_bill.pdf",
  "sizeBytes": 12345,
  "storedPath": "C:/.../uploads/169..._aug_bill.pdf",
  "uploadedAt": "2025-08-18T12:34:56Z",
  "analysis": {
    "success": true,
    "fields": {
      "billingPeriodStart": "2025-07-01",
      "billingPeriodEnd": "2025-07-31",
      "totalUsage": "1004",
      "usageUnit": "kWh",
      "amountDue": "$158.61",
      "dueDate": "2025-09-02",
      "lineItems": [{ "name": "Generation", "amount": "$59.65" }],
      "rawTextSample": "..."
    },
    "summary": "Billing period ... Recommendations: ...",
    "diagnostics": {
      "mode": "advanced",
      "vendor": "dominion_energy",
      "filename": "aug_bill.pdf",
      "contentType": "application/pdf",
      "textChars": "12345"
    }
  }
}
```



### Python Services (both basic & advanced)

**GET** `/health → {"ok": true, "service": "basic|advanced"}`
**POST** `/analyze`
- Content-Type: `multipart/form-data`
- Parts:
  - `file`: PDF/image
  - `metadata`: JSON string (optional; enriches summary with billType/region/household size)
- Response:
```
  {
  "success": true,
  "fields": {
    "billingPeriodStart": "...",
    "billingPeriodEnd": "...",
    "totalUsage": "...",
    "usageUnit": "kWh|therms|gal",
    "amountDue": "...",
    "dueDate": "...",
    "lineItems": [ { "name": "...", "amount": "$..." } ],
    "rawTextSample": "..."
  },
  "summary": "...",
  "diagnostics": {
    "mode": "basic|advanced",
    "vendor": "dominion_energy|washington_gas|unknown",
    "filename": "...",
    "contentType": "application/pdf",
    "textChars": "12345"
  }
}
```

## 🧭 Routing Logic (Backend)
The frontend sends `metadata.analysisMode`. The backend selects the correct WebClient:
- `"advanced"` → base URL `http://127.0.0.1:8015` → `POST /analyze`
- `"basic"` → base URL `http://127.0.0.1:8025` → `POST /analyze`

Optional: if the advanced call fails, fallback to basic.

## 🧪 Manual Testing
Advanced (direct):
```
curl -X POST "http://127.0.0.1:8015/analyze" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/bill.pdf" \
  -F 'metadata={"billType":"electricity","region":"VA","householdSize":3}'
```

Basic (direct):
```
curl -X POST "http://127.0.0.1:8025/analyze" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/bill.pdf" \
  -F 'metadata={"billType":"gas","region":"VA","householdSize":3}'
```
Backend endpoint (through frontend or Postman):
- URL: http://localhost:8080/api/bills/upload
- Body: multipart/form-data with file + metadata (stringified JSON)

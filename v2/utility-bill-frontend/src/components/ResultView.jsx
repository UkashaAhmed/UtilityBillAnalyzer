import { useState } from "react";

export default function ResultView({ upload }) {
  const [showRaw, setShowRaw] = useState(false);

  const ai = upload?.analysis;
  const hasAnalysis = !!(ai?.fields || ai?.summary);
  const mode = (ai?.diagnostics?.mode || "basic").toString();
  const vendor = ai?.diagnostics?.vendor;

  const fileName = upload?.fileName || upload?.filename || upload?.originalFilename;
  const storedPath = upload?.storedPath || upload?.path;
  const uploadedAt = upload?.uploadedAt || upload?.timestamp;
  const size = upload?.sizeBytes ?? upload?.size;

  return (
    <div className="result">
      <h3>Result</h3>

      <UploadDetails fileName={fileName} size={size} storedPath={storedPath} uploadedAt={uploadedAt} mode={mode} vendor={vendor} />

      {hasAnalysis ? (
        <>
          <section className="card subcard">
            <h4>AI Summary</h4>
            {ai?.summary ? <pre className="plain">{ai.summary}</pre> : <div className="hint">No summary provided.</div>}
          </section>

          <section className="card subcard">
            <h4>Key Fields</h4>
            <div className="kv">
              <Row k="Billing Start" v={ai?.fields?.billingPeriodStart} />
              <Row k="Billing End" v={ai?.fields?.billingPeriodEnd} />
              <Row
                k="Usage"
                v={
                  ai?.fields?.totalUsage
                    ? `${ai.fields.totalUsage}${ai?.fields?.usageUnit ? " " + ai.fields.usageUnit : ""}`
                    : undefined
                }
              />
              <Row k="Amount Due" v={ai?.fields?.amountDue} />
              <Row k="Due Date" v={ai?.fields?.dueDate} />
            </div>

            {Array.isArray(ai?.fields?.lineItems) && ai.fields.lineItems.length > 0 && (
              <>
                <h4 style={{ marginTop: 14 }}>Line Items</h4>
                <ul className="list">
                  {ai.fields.lineItems.map((li, idx) => (
                    <li key={idx}>
                      <span>{li.name}</span>
                      <span className="pill">{li.amount}</span>
                    </li>
                  ))}
                </ul>
              </>
            )}
          </section>

          {ai?.diagnostics && (
            <section className="card subcard">
              <h4>Diagnostics</h4>
              <div className="kv">
                <Row k="Mode" v={ai.diagnostics.mode} />
                <Row k="Vendor" v={ai.diagnostics.vendor} />
                <Row k="Filename" v={ai.diagnostics.filename} />
                <Row k="Content Type" v={ai.diagnostics.contentType} />
                <Row k="Text Length" v={ai.diagnostics.textChars} />
              </div>
            </section>
          )}
        </>
      ) : (
        <div className="hint" style={{ marginTop: 8 }}>
          No AI analysis yet. (This is fine if the AI service is offline or returned nothing.)
        </div>
      )}

      <div style={{ marginTop: 12 }}>
        <button className="btn" type="button" onClick={() => setShowRaw((s) => !s)}>
          {showRaw ? "Hide Raw JSON" : "Show Raw JSON"}
        </button>
      </div>

      {showRaw && <pre className="json" style={{ marginTop: 12 }}>{JSON.stringify(upload, null, 2)}</pre>}
    </div>
  );
}

function UploadDetails({ fileName, size, storedPath, uploadedAt, mode, vendor }) {
  return (
    <section className="card subcard">
      <h4>Upload Receipt</h4>
      <div className="kv">
        <Row k="File Name" v={fileName} />
        <Row k="Size" v={Number.isFinite(Number(size)) ? `${Math.round(Number(size) / 1024)} KB` : undefined} />
        <Row k="Stored Path" v={storedPath} />
        <Row k="Uploaded At" v={uploadedAt} />
        <Row k="Mode" v={mode} />
        {vendor && <Row k="Vendor" v={vendor} />}
      </div>
    </section>
  );
}

function Row({ k, v }) {
  if (v === undefined || v === null || v === "") return null;
  return (
    <div className="row">
      <div className="k">{k}</div>
      <div className="v">{String(v)}</div>
    </div>
  );
}

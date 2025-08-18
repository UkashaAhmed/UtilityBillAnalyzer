import { useEffect, useMemo, useState } from "react";
import client from "../api/client";
import ResultView from "./ResultView";

const initialMeta = {
  customerId: "",
  billType: "electricity", // electricity | water | gas
  region: "VA",
  householdSize: 4,
  notes: "",
  analysisMode: "basic", // <-- this controls routing on the backend
};

const LS_KEY = "uba.history";

export default function UploadBill() {
  const [file, setFile] = useState(null);
  const [fileUrl, setFileUrl] = useState("");
  const [meta, setMeta] = useState(initialMeta);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [response, setResponse] = useState(null);
  const [error, setError] = useState("");
  const [history, setHistory] = useState(() => loadHistory());

  useEffect(() => {
    return () => { if (fileUrl) URL.revokeObjectURL(fileUrl); };
  }, [fileUrl]);

  const isPdf = useMemo(() => !!file && /\.pdf$/i.test(file.name), [file]);
  const isImg = useMemo(() => !!file && /^image\//i.test(file.type), [file]);

  const onChangeMeta = (e) => {
    const { name, value } = e.target;
    setMeta((m) => ({ ...m, [name]: name === "householdSize" ? Number(value) : value }));
  };

  const onFileChange = (e) => {
    const f = e.target.files?.[0] || null;
    setFile(f);
    setResponse(null);
    setError("");
    if (fileUrl) URL.revokeObjectURL(fileUrl);
    if (f) setFileUrl(URL.createObjectURL(f));
  };

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setResponse(null);

    if (!file) {
      setError("Please choose a PDF or image file.");
      return;
    }

    try {
      setUploading(true);
      setProgress(0);

      const form = new FormData();
      form.append("file", file);
      form.append("metadata", JSON.stringify(meta)); // backend uses analysisMode to choose AI

      const res = await client.post("/api/bills/upload", form, {
        headers: { "Content-Type": "multipart/form-data" },
        onUploadProgress: (pe) => {
          if (pe.total) setProgress(Math.round((pe.loaded * 100) / pe.total));
        },
      });

      setResponse(res.data);
      saveHistory(setHistory, {
        ts: Date.now(),
        name: file.name,
        size: file.size,
        meta,
        response: res.data,
      });
    } catch (err) {
      const msg =
        err?.response?.data?.message ||
        err?.response?.data?.error ||
        err?.message ||
        "Upload failed";
      setError(msg);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="card">
      <h2>Upload Utility Bill</h2>

      <form onSubmit={onSubmit} className="form">
        <div className="form-row">
          <label>Bill File (PDF or Image)</label>
          <input type="file" accept="application/pdf,image/*" onChange={onFileChange} />
          {file && (
            <div className="hint">
              Selected: <strong>{file.name}</strong> ({Math.round(file.size / 1024)} KB)
            </div>
          )}
        </div>

        {fileUrl && (
          <div className="preview">
            {isPdf ? (
              <embed src={fileUrl} type="application/pdf" className="preview-frame" />
            ) : isImg ? (
              <img src={fileUrl} className="preview-img" alt="preview" />
            ) : (
              <div className="hint">No preview for this file type.</div>
            )}
          </div>
        )}

        <div className="grid-2">
          <div className="form-row">
            <label>Customer ID</label>
            <input name="customerId" value={meta.customerId} onChange={onChangeMeta} placeholder="e.g., 12345" />
          </div>
          <div className="form-row">
            <label>Bill Type</label>
            <select name="billType" value={meta.billType} onChange={onChangeMeta}>
              <option value="electricity">Electricity</option>
              <option value="water">Water</option>
              <option value="gas">Gas</option>
            </select>
          </div>
        </div>

        <div className="grid-2">
          <div className="form-row">
            <label>Region/State</label>
            <input name="region" value={meta.region} onChange={onChangeMeta} placeholder="e.g., VA" />
          </div>
          <div className="form-row">
            <label>Household Size</label>
            <input type="number" min="1" name="householdSize" value={meta.householdSize} onChange={onChangeMeta} />
          </div>
        </div>

        <div className="form-row">
          <label>Notes (optional)</label>
          <textarea name="notes" value={meta.notes} onChange={onChangeMeta} placeholder="Anything specific about this bill..." rows={3} />
        </div>

        <div className="form-row">
          <label>Analysis Mode</label>
          <select name="analysisMode" value={meta.analysisMode} onChange={onChangeMeta}>
            <option value="basic">Basic (fast)</option>
            <option value="advanced">Advanced (for complex bills)</option>
          </select>
          <div className="hint">
            Your selection tells the backend which AI service to use (Basic on 8025, Advanced on 8015).
          </div>
        </div>

        <button className="btn" type="submit" disabled={uploading}>
          {uploading ? "Uploading..." : "Upload"}
        </button>

        {uploading && (
          <div className="progress">
            <div className="bar" style={{ width: `${progress}%` }} />
          </div>
        )}

        {error && <div className="error">{error}</div>}
      </form>

      {response && <ResultView upload={response} />}

      <div className="history">
        <h3>Recent Uploads</h3>
        {history.length === 0 ? (
          <div className="hint">No uploads yet.</div>
        ) : (
          <ul className="list">
            {history.map((h, i) => (
              <li key={i}>
                <span>{new Date(h.ts).toLocaleString()}</span>
                <span className="sep">•</span>
                <span>{h.name}</span>
                <span className="sep">•</span>
                <span className="pill">{Math.round(h.size / 1024)} KB</span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

function loadHistory() {
  try {
    const raw = localStorage.getItem(LS_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}
function saveHistory(setHistory, item) {
  const next = [item, ...loadHistory()].slice(0, 10);
  localStorage.setItem(LS_KEY, JSON.stringify(next));
  setHistory(next);
}

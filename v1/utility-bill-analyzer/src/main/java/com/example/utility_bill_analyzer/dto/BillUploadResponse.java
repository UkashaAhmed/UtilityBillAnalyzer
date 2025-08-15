package com.example.utility_bill_analyzer.dto;

public class BillUploadResponse {
    private String billId;
    private String fileName;
    private long sizeBytes;
    private String storedPath;
    private String uploadedAt; // ISO-8601 string
    private AnalyzeResponseDto analysis; // optional; can be null

    public BillUploadResponse() {}

    public String getBillId() { return billId; }
    public void setBillId(String billId) { this.billId = billId; }

    public String getFileName() { return fileName; }
    public void setFileName(String fileName) { this.fileName = fileName; }

    public long getSizeBytes() { return sizeBytes; }
    public void setSizeBytes(long sizeBytes) { this.sizeBytes = sizeBytes; }

    public String getStoredPath() { return storedPath; }
    public void setStoredPath(String storedPath) { this.storedPath = storedPath; }

    public String getUploadedAt() { return uploadedAt; }
    public void setUploadedAt(String uploadedAt) { this.uploadedAt = uploadedAt; }

    public AnalyzeResponseDto getAnalysis() { return analysis; }
    public void setAnalysis(AnalyzeResponseDto analysis) { this.analysis = analysis; }
}

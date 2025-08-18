package com.example.utility_bill_analyzer.dto;

import java.util.Map;

public class AnalyzeResponseDto {
    private boolean success;
    private ExtractedFieldsDto fields;
    private String summary;
    private Map<String, String> diagnostics;

    public boolean isSuccess() { return success; }
    public void setSuccess(boolean v) { this.success = v; }
    public ExtractedFieldsDto getFields() { return fields; }
    public void setFields(ExtractedFieldsDto v) { this.fields = v; }
    public String getSummary() { return summary; }
    public void setSummary(String v) { this.summary = v; }
    public Map<String, String> getDiagnostics() { return diagnostics; }
    public void setDiagnostics(Map<String, String> v) { this.diagnostics = v; }
}

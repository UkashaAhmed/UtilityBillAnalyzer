package com.example.utility_bill_analyzer.dto;

public class BillMetadata {
    private String customerId;
    private String billType;      // electricity | water | gas
    private String region;        // e.g., VA
    private Integer householdSize;
    private String notes;
    private String analysisMode;  // "basic" | "advanced"

    public BillMetadata() {}

    public String getCustomerId() { return customerId; }
    public void setCustomerId(String customerId) { this.customerId = customerId; }

    public String getBillType() { return billType; }
    public void setBillType(String billType) { this.billType = billType; }

    public String getRegion() { return region; }
    public void setRegion(String region) { this.region = region; }

    public Integer getHouseholdSize() { return householdSize; }
    public void setHouseholdSize(Integer householdSize) { this.householdSize = householdSize; }

    public String getNotes() { return notes; }
    public void setNotes(String notes) { this.notes = notes; }

    public String getAnalysisMode() { return analysisMode; }
    public void setAnalysisMode(String analysisMode) { this.analysisMode = analysisMode; }
}

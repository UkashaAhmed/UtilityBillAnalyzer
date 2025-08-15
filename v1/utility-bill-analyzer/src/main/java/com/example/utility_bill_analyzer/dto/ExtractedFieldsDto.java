package com.example.utility_bill_analyzer.dto;

import java.util.List;
import java.util.Map;

public class ExtractedFieldsDto {
    private String billingPeriodStart;
    private String billingPeriodEnd;
    private String totalUsage;
    private String usageUnit;
    private String amountDue;
    private String dueDate;
    private List<Map<String, String>> lineItems;
    private String rawTextSample;

    public String getBillingPeriodStart() { return billingPeriodStart; }
    public void setBillingPeriodStart(String v) { this.billingPeriodStart = v; }
    public String getBillingPeriodEnd() { return billingPeriodEnd; }
    public void setBillingPeriodEnd(String v) { this.billingPeriodEnd = v; }
    public String getTotalUsage() { return totalUsage; }
    public void setTotalUsage(String v) { this.totalUsage = v; }
    public String getUsageUnit() { return usageUnit; }
    public void setUsageUnit(String v) { this.usageUnit = v; }
    public String getAmountDue() { return amountDue; }
    public void setAmountDue(String v) { this.amountDue = v; }
    public String getDueDate() { return dueDate; }
    public void setDueDate(String v) { this.dueDate = v; }
    public List<Map<String, String>> getLineItems() { return lineItems; }
    public void setLineItems(List<Map<String, String>> v) { this.lineItems = v; }
    public String getRawTextSample() { return rawTextSample; }
    public void setRawTextSample(String v) { this.rawTextSample = v; }
}

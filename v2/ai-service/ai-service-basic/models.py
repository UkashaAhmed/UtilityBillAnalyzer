from pydantic import BaseModel
from typing import Optional, List, Dict

class BillMetadata(BaseModel):
    customerId: Optional[str] = None
    billType: Optional[str] = None  # electricity | water | gas
    region: Optional[str] = None    # e.g., VA
    householdSize: Optional[int] = None
    notes: Optional[str] = None
    analysisMode: Optional[str] = "basic"  # "basic" | "advanced"

class ExtractedFields(BaseModel):
    billingPeriodStart: Optional[str] = None
    billingPeriodEnd: Optional[str] = None
    totalUsage: Optional[str] = None
    usageUnit: Optional[str] = None
    amountDue: Optional[str] = None
    dueDate: Optional[str] = None
    lineItems: Optional[List[Dict[str, str]]] = None
    rawTextSample: Optional[str] = None

class AnalyzeResponse(BaseModel):
    success: bool
    fields: ExtractedFields
    summary: str
    diagnostics: Dict[str, str] = {}

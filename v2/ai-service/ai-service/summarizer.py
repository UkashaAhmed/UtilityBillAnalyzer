from typing import List, Optional
from models import ExtractedFields

def _money(m: Optional[str]) -> str:
    if not m: return "N/A"
    return m if m.strip().startswith("$") else f"${m}"

def recommendations(fields: ExtractedFields, vendor: Optional[str]) -> List[str]:
    recs: List[str] = []
    unit = (fields.usageUnit or "").lower()
    if unit == "kwh":
        recs += ["Set thermostat ~78°F + fans", "Run dishwasher/laundry off-peak", "Change HVAC filters; seal air leaks"]
    elif unit == "therms":
        recs += ["Water heater ~120°F", "Fix leaks; add low-flow showerheads", "Weather-strip doors/windows"]

    if vendor == "dominion_energy":
        recs += ["Consider Budget Billing", "Enable Usage Alerts", "Use Bill Calculator to see line-item impact"]
    if vendor == "washington_gas":
        recs += ["WNA can shift charges with weather", "Consider Customer Choice Program to compare suppliers"]
    return recs

def summarize_adv(fields: ExtractedFields, bill_type: Optional[str], region: Optional[str],
                  household_size: Optional[int], vendor: Optional[str]) -> str:
    usage = f"{fields.totalUsage or 'unknown'} {fields.usageUnit or ''}".strip()
    lines = [
        f"Billing period: {fields.billingPeriodStart or '?'} to {fields.billingPeriodEnd or '?'}.",
        f"Amount due: {_money(fields.amountDue)}. Due date: {fields.dueDate or 'N/A'}.",
        f"Recorded usage: {usage}.",
        f"Bill type: {bill_type or 'unknown'}. Region: {region or 'unspecified'}. Household size: {household_size or 'unspecified'}.",
        "Recommendations:"
    ]
    for r in recommendations(fields, vendor):
        lines.append(f"- {r}")
    return "\n".join(lines)

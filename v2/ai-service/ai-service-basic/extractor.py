import re
from typing import List, Dict
from models import ExtractedFields

_money = r"\$?\s?\d{1,3}(?:,\d{3})*(?:\.\d{2})?"
_date = r"(?:\d{4}[-/]\d{2}[-/]\d{2}|\d{2}[-/]\d{2}[-/]\d{4})"
_units = r"(kWh|gal|gallons|therms)"

def _find(pattern: str, text: str, flags=0):
    m = re.search(pattern, text, flags)
    return m.group(0).strip() if m else None

def extract_fields(text: str) -> ExtractedFields:
    # Billing period
    start, end = None, None
    m = re.search(rf"Billing\s*Period[:\s]+({_date})\s*(?:to|-|–)\s*({_date})", text, flags=re.I)
    if m:
        start, end = m.group(1), m.group(2)

    # Amount due
    amount_due = None
    m = re.search(rf"(Total\s*Amount\s*Due|Amount\s*Due)[:\s]+({_money})", text, flags=re.I)
    if m:
        m2 = re.search(_money, m.group(0))
        if m2: amount_due = m2.group(0)

    # Due date
    due_date = None
    m = re.search(rf"(Due\s*Date)[:\s]+({_date})", text, flags=re.I)
    if m:
        due_date = m.group(2)

    # Usage + unit
    total_usage, unit = None, None
    m = re.search(rf"(Total\s*Usage)[:\s]+(\d+(?:,\d+)?)\s*{_units}", text, flags=re.I)
    if m:
        total_usage = m.group(2)
        unit = m.group(3)

    # Line items (very rough heuristic)
    line_items: List[Dict[str, str]] = []
    for line in text.splitlines():
        if '-' in line and re.search(_money, line):
            name = line.split('-')[0].strip()
            amt_m = re.search(_money, line)
            if name and amt_m:
                line_items.append({"name": name, "amount": amt_m.group(0)})

    sample = "\n".join(text.splitlines()[:10])

    return ExtractedFields(
        billingPeriodStart=start,
        billingPeriodEnd=end,
        totalUsage=total_usage,
        usageUnit=unit,
        amountDue=amount_due,
        dueDate=due_date,
        lineItems=line_items or None,
        rawTextSample=sample
    )

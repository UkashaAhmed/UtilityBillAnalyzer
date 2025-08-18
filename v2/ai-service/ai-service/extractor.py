import re
from typing import List, Dict, Optional, Tuple
from models import ExtractedFields

_MONEY = r"\$?\s?\d{1,3}(?:,\d{3})*(?:\.\d{2})?"
_MON_DD_YYYY = r"[A-Za-z]{3,9}\s+\d{1,2},\s*\d{4}"
_MM_DD_YY = r"\d{2}/\d{2}/\d{2}"
_DATE_FLEX = rf"(?:{_MON_DD_YYYY}|\d{{4}}[-/]\d{{2}}[-/]\d{{2}}|\d{{2}}[-/]\d{{2}}[-/]\d{{4}})"

def _cap(p: str, t: str, flags=0) -> Optional[str]:
    m = re.search(p, t, flags)
    return m.group(1).strip() if m else None

def _caps2(p: str, t: str, flags=0) -> Tuple[Optional[str], Optional[str]]:
    m = re.search(p, t, flags)
    return (m.group(1).strip(), m.group(2).strip()) if m else (None, None)

def _moneyify(x: Optional[str]) -> Optional[str]:
    if not x: return None
    x = x.strip()
    return x if x.startswith("$") else f"${x}"

def detect_vendor(text: str) -> Optional[str]:
    tl = text.lower()
    if "dominion energy" in tl or "dominionenergy.com" in tl:
        return "dominion_energy"
    if "washington gas" in tl or "washgas" in tl:
        return "washington_gas"
    return None

def extract_dominion(text: str) -> ExtractedFields:
    start, end = _caps2(rf"Billing\s*period:\s*({_MM_DD_YY})\s*-\s*({_MM_DD_YY})", text, re.I)
    kwh = _cap(r"Billable\s*Usage\s*\(kWh\).*?(\d{1,6})\b", text, re.I)
    amount = _cap(rf"Amount\s*Due\s*({_MONEY})", text, re.I)
    due = _cap(rf"Draft\s*Date\s*({_MON_DD_YYYY})", text, re.I) or _cap(rf"Due\s*Date[:\s]+({_DATE_FLEX})", text, re.I)
    items: List[Dict[str,str]] = []
    for line in text.splitlines():
        s = line.strip()
        m = re.search(rf"([A-Za-z][A-Za-z\s\(\)/&\.\-]+?)\s+({_MONEY})\s*$", s)
        if m:
            items.append({"name": m.group(1).strip().rstrip(":"), "amount": _moneyify(m.group(2))})
    return ExtractedFields(
        billingPeriodStart=start, billingPeriodEnd=end,
        totalUsage=kwh, usageUnit="kWh" if kwh else None,
        amountDue=amount, dueDate=due,
        lineItems=items or None,
        rawTextSample="\n".join(text.splitlines()[:12])
    )

def extract_washgas(text: str) -> ExtractedFields:
    start, end = _caps2(rf"Invoice\s*Period:\s*({_MON_DD_YYYY})\s*-\s*({_MON_DD_YYYY})", text, re.I)
    therms = _cap(r"Total\s+Therms.*?(\d+(?:\.\d+)?)", text, re.I)
    amount = _cap(rf"Total\s+to\s+pay\s*({_MONEY})", text, re.I) or _cap(rf"Total\s+Current\s+Washington\s+Gas\s+Charges\s*({_MONEY})", text, re.I)
    due = _cap(rf"due\s+(?:to\s+be\s+collected\s+)?on\s+({_MON_DD_YYYY})", text, re.I) or _cap(rf"Due\s*Date[:\s]+({_DATE_FLEX})", text, re.I)
    items: List[Dict[str,str]] = []
    for line in text.splitlines():
        s = line.strip()
        m = re.search(rf"([A-Za-z][A-Za-z\s\(\)/&\.\-]+?)\s+({_MONEY})\s*$", s)
        if m:
            items.append({"name": m.group(1).strip().rstrip(":"), "amount": _moneyify(m.group(2))})
    return ExtractedFields(
        billingPeriodStart=start, billingPeriodEnd=end,
        totalUsage=therms, usageUnit="therms" if therms else None,
        amountDue=amount, dueDate=due,
        lineItems=items or None,
        rawTextSample="\n".join(text.splitlines()[:12])
    )

def extract_generic_advanced(text: str) -> ExtractedFields:
    start, end = _caps2(rf"(?:Billing|Invoice)\s*(?:Period)?[:\s]+({_DATE_FLEX})\s*(?:to|-|–)\s*({_DATE_FLEX})", text, re.I)
    amount = _cap(rf"(?:Total\s+to\s+pay|Amount\s*Due|Total\s+Charges\s+This\s+Period)\s*({_MONEY})", text, re.I)
    usage_and_unit = _cap(rf"(?:Total\s+Usage|Billable\s+Usage).*?(\d+(?:\.\d+)?\s*(kWh|therms|gal|gallons))", text, re.I)
    total, unit = None, None
    if usage_and_unit:
        m = re.search(r"(\d+(?:\.\d+)?)\s*(kWh|therms|gal|gallons)", usage_and_unit, re.I)
        if m: total, unit = m.group(1), m.group(2)
    due = _cap(rf"Due\s*Date[:\s]+({_DATE_FLEX})", text, re.I)
    items: List[Dict[str,str]] = []
    for line in text.splitlines():
        s = line.strip()
        m = re.search(rf"([A-Za-z][A-Za-z\s\(\)/&\.\-]+?)\s+({_MONEY})\s*$", s)
        if m:
            items.append({"name": m.group(1).strip().rstrip(":"), "amount": _moneyify(m.group(2))})
    return ExtractedFields(
        billingPeriodStart=start, billingPeriodEnd=end,
        totalUsage=total, usageUnit=unit,
        amountDue=amount, dueDate=due,
        lineItems=items or None,
        rawTextSample="\n".join(text.splitlines()[:12])
    )

def extract_fields_advanced(text: str):
    vendor = detect_vendor(text)
    if vendor == "dominion_energy":
        return extract_dominion(text), vendor
    if vendor == "washington_gas":
        return extract_washgas(text), vendor
    return extract_generic_advanced(text), vendor

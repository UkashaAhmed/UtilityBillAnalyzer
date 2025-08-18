from typing import Optional
from models import ExtractedFields

def _fmt_money(m: Optional[str]) -> str:
    if not m: return "N/A"
    return m if m.strip().startswith("$") else f"${m}"

def summarize(fields: ExtractedFields, bill_type: Optional[str], region: Optional[str], household_size: Optional[int]) -> str:
    usage = f"{fields.totalUsage or 'unknown'} {fields.usageUnit or ''}".strip()
    amount = _fmt_money(fields.amountDue)
    period = f"{fields.billingPeriodStart or '?'} to {fields.billingPeriodEnd or '?'}"
    due = fields.dueDate or "N/A"

    tips = []
    unit = (fields.usageUnit or '').lower()
    if unit == 'kwh':
        tips += [
            'Set AC to 78°F; use fans to feel cooler.',
            'Run dishwasher/laundry in off-peak hours.',
            'Replace/clean HVAC filters monthly; seal air leaks.'
        ]
    elif unit in ('gal', 'gallons'):
        tips += [
            'Fix leaks in faucets/toilets; they waste hundreds of gallons.',
            'Install low-flow showerheads and aerators.',
            'Run full loads only for dishwasher/washer.'
        ]
    else:
        tips += [
            'Check runtimes on major appliances for anomalies.',
            'Compare week-over-week usage for spikes.'
        ]

    lines = [
        f"Billing period: {period}.",
        f"Amount due: {amount}. Due date: {due}.",
        f"Recorded usage: {usage}.",
        f"Bill type: {bill_type or 'unknown'}. Region: {region or 'unspecified'}. Household size: {household_size or 'unspecified'}.",
        "Top tips:",
        *[f"- {t}" for t in tips]
    ]
    return "\n".join(lines)

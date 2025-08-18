# Simple shim so imports like `from advanced_extractor import extract_fields_advanced`
# keep working even though your file is named extractor.py
from extractor import extract_fields as extract_fields_advanced

# matcher.py
import re
from rapidfuzz import process, fuzz

MASTER_PARTY_DIRECTORY = ["Rahul Traders", "Sharma Medical Store", "Abc Electronics", "Techsoft"]

def clean_and_resolve_party(noisy_name: str) -> str:
    """Normalizes financial string clutter into clean canonical corporate profiles."""
    if not noisy_name or noisy_name.strip() == "":
        return "Unknown"
        
    cleaned = noisy_name.upper()
    
    # Strip banking networks and transaction route codes
    noise_patterns = [
        r'UPI/\d+/', r'IMPS/', r'NEFT\s+CR\s+', r'RTGS\s+FROM\s+', 
        r'\s+JAIPUR', r'\s+BOMBAY', r'\s+DELHI', r'\s+PVT\s+LTD', r'\s+LTD', r'\s+INC'
    ]
    for pattern in noise_patterns:
        cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE)
        
    cleaned = cleaned.strip().title()
    if "Upi To" in cleaned: cleaned = cleaned.replace("Upi To ", "")
    if "Gst Payment" in cleaned: return "Government"
    if "Atm Cash Wd" in cleaned: return "Self"
    
    # Fuzzy-match string distance computation calculations
    match = process.extractOne(cleaned, MASTER_PARTY_DIRECTORY, scorer=fuzz.WRatio)
    if match and match[1] >= 70:
        return match[0]
        
    MASTER_PARTY_DIRECTORY.append(cleaned)
    return cleaned
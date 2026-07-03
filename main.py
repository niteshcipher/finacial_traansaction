# main.py
import os
import time
from extractor import extract_raw_text, parse_entities
from matcher import clean_and_resolve_party

TRANSACTION_LEDGER = []
SEEN_TRANSACTION_HASHES = set()

def pipeline_process_document(file_path: str):
    """Processes a physical file from the data folder."""
    print(f"\n🚀 Processing File: {os.path.basename(file_path)}")
    start_time = time.time()
    
    # 1. Extract raw text from CSV, Excel, or PDF
    raw_text = extract_raw_text(file_path)
    if not raw_text.strip():
        print(f"⚠️ Could not extract text from {file_path}. Skipping.")
        return
        
    # 2. Extract entities using local GLiNER
    extracted = parse_entities(raw_text)
    
    # 3. Clean and fuzzy match the company name
    final_party = clean_and_resolve_party(extracted["party"])
    
    # 4. Create semantic fingerprint for duplicate prevention
    tx_fingerprint = f"{extracted['date']}_{final_party}_{extracted['amount']}"
    
    if tx_fingerprint in SEEN_TRANSACTION_HASHES:
        print(f"⚠️ Duplicate detected for {final_party} ({extracted['amount']}). Skipping.")
        return
        
    SEEN_TRANSACTION_HASHES.add(tx_fingerprint)
    
    # 5. Append to master ledger list
    TRANSACTION_LEDGER.append({
        "Date": extracted["date"] or "Unknown Date",
        "Party": final_party,
        "Amount": extracted["amount"] or "0.00",
        "Type": extracted["type"] or "Entry"
    })
    
    print(f"   Mapped: '{extracted['party']}' ➔ '{final_party}' | Amount: {extracted['amount']}")
    print(f"✅ Completed in {time.time() - start_time:.2f}s")

def display_party_ledgers():
    """Groups processed entries and generates formatted dynamic ledgers."""
    if not TRANSACTION_LEDGER:
        print("\n❌ Ledger is empty. No files processed successfully.")
        return

    print("\n" + "="*50)
    print("        GENERATED INTELLIGENT PARTY LEDGERS       ")
    print("="*50)
    
    unique_parties = set(tx["Party"] for tx in TRANSACTION_LEDGER)
    for party in unique_parties:
        print(f"\n📖 LEDGER FOR: {party}")
        print("-" * 45)
        print(f"{'Date':<15} | {'Type':<12} | {'Amount':<12}")
        print("-" * 45)
        
        for tx in TRANSACTION_LEDGER:
            if tx["Party"] == party:
                print(f"{tx['Date']:<15} | {tx['Type']:<12} | {tx['Amount']:<12}")
        print("-" * 45)

# --- Live Batch Process Run ---
if __name__ == "__main__":
    DATA_DIR = "data"
    
    # Check if data folder exists, if not create it
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        print(f"Created empty '{DATA_DIR}/' directory. Please drop financial files there!")
    
    # List all supported files in the data folder
    valid_extensions = ('.csv', '.xlsx', '.pdf')
    files_to_process = [os.path.join(DATA_DIR, f) for f in os.listdir(DATA_DIR) if f.lower().endswith(valid_extensions)]
    
    if not files_to_process:
        print(f"\n👉 Your pipeline is ready! Drop some .pdf, .csv, or .xlsx financial files inside the 'data' folder in VS Code, then run this script again.")
    else:
        print(f"Found {len(files_to_process)} file(s) in batch. Starting AI processing engine...")
        for file_path in files_to_process:
            pipeline_process_document(file_path)
            
        display_party_ledgers()
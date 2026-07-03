# extractor.py
import os
import json
import pandas as pd
import pdfplumber
from pydantic import BaseModel, Field
from typing import List, Literal
from groq import Groq
from dotenv import load_dotenv
import base64

# --- INITIALIZATION AREA ---
# Load variables from the .env file into os.environ
load_dotenv()

# Safely initialize the Groq client globally
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))


# --- 1. PYDANTIC DATA STRUCTURAL SCHEMAS ---
class TransactionEntry(BaseModel):
    documentType: Literal["Invoice", "Bank Statement", "Unclassified"] = Field(
        description="Categorize as 'Invoice' for single bills/receipts, or 'Bank Statement' if tracking ledger rows."
    )
    invoiceNo: str = Field(description="The invoice or billing identification string if available, otherwise 'N/A'")
    date: str = Field(description="The formal document date sequence parsed directly from the row text.")
    party: str = Field(description="The counterparty, recipient name, or the bank transaction description column entry string.")
    seller: str = Field(description="The issuer/vendor company name for invoices, or 'Bank System' for statement records.")
    amount: float = Field(description="The exact absolute transaction amount value as a decimal float.")
    txDirection: Literal["Debit", "Credit"] = Field(
        description="Set to 'Debit' for outflows/payments, or 'Credit' for inflows/deposits."
    )

class DocumentExtractionResult(BaseModel):
    entries: List[TransactionEntry]


# --- 2. FILE INGESTION LAYER ---
def extract_raw_text(file_path: str) -> str:
    """
    Ingestion Layer: Extracts raw text matrices cleanly out of file formats.
    Returns an empty string instead of None to prevent 'NoneType' attribute crashes.
    """
    try:
        ext = os.path.splitext(file_path)[-1].lower()
        
        if ext in ['.csv', '.xlsx']:
            df = pd.read_csv(file_path) if ext == '.csv' else pd.read_excel(file_path)
            if df.empty: 
                return ""
            
            # Clean and format null layout structures safely
            df = df.fillna("")
            text_lines = []
            for _, row in df.iterrows():
                # Filter out stringified 'nan' values safely
                row_strings = [str(val).strip() for val in row.values if val != "" and str(val).lower() != 'nan']
                # Join columns with a structural pipe to preserve schema alignment for the LLM
                line_content = " | ".join(row_strings)
                if line_content.strip():
                    text_lines.append(line_content)
            return " \n ".join(text_lines)
            
        elif ext == '.pdf':
            with pdfplumber.open(file_path) as pdf:
                extracted_pages = [p.extract_text() for p in pdf.pages if p.extract_text()]
                return " \n ".join(extracted_pages)
                
    except Exception as e:
        print(f"Error parsing raw text in ingest phase: {e}")
        
    return ""  # Always guarantee a string back


# --- 3. GROQ LLM PARSING ENGINE ---
def classify_and_parse(text: str) -> list:
    """
    Groq IDP Engine: Uses fast semantic intelligence with resilient
    dual-format fallback parsing to prevent Pydantic structure crashes.
    """
    if not text.strip():
        return [{
            "documentType": "Unclassified", "invoiceNo": "N/A", "date": "Unknown Date",
            "party": "General Entry", "seller": "N/A", "amount": 0.0, "txDirection": "Debit"
        }]

    prompt = f"""
    You are an expert financial document parser. Analyze the text below and extract all ledger or item transactions.
    
    CRITICAL OUTPUT RULE:
    Your JSON response MUST strictly follow this structure. You must nest the items inside a root key named "entries":
    {{
        "entries": [
            {{
                "documentType": "Bank Statement" or "Invoice",
                "invoiceNo": "string or N/A",
                "date": "string",
                "party": "string",
                "seller": "string",
                "amount": float,
                "txDirection": "Debit" or "Credit"
            }}
        ]
    }}

    Raw Document Text:
    ---
    {text}
    ---
    """

    try:
        # Call Groq endpoint using the recommended JSON object configuration
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile", 
            messages=[
                {"role": "system", "content": "You are a financial processor that extracts text data into perfectly structured JSON arrays based on the provided schema."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object", "schema": DocumentExtractionResult.model_json_schema()},
        )
        
        raw_json_string = completion.choices[0].message.content
        raw_data = json.loads(raw_json_string)
        
        # Scenario A: LLM honors the nested "entries" array schema layout
        if "entries" in raw_data and isinstance(raw_data["entries"], list):
            validated_result = DocumentExtractionResult.model_validate(raw_data)
            return [entry.model_dump() for entry in validated_result.entries]
            
        # Scenario B: LLM shortcuts the system layout and returns a flat dictionary root directly
        else:
            # Map snake_case or typos back to expected Pydantic parameters
            normalized_entry = {
                "documentType": raw_data.get("documentType", raw_data.get("document_type", "Unclassified")),
                "invoiceNo": raw_data.get("invoiceNo", raw_data.get("invoice_no", "N/A")),
                "date": raw_data.get("date", "Unknown"),
                "party": raw_data.get("party", "General Entry"),
                "seller": raw_data.get("seller", "N/A"),
                "amount": float(raw_data.get("amount", 0.0)),
                "txDirection": raw_data.get("txDirection", raw_data.get("tx_direction", "Debit"))
            }
            
            # Wrap standard flat layout back to match target object definition schema safely
            validated_result = DocumentExtractionResult.model_validate({"entries": [normalized_entry]})
            return [entry.model_dump() for entry in validated_result.entries]

    except Exception as e:
        print(f"Groq Parser Engine exception tripped: {e}")
        return [{
            "documentType": "Unclassified", "invoiceNo": "N/A", "date": "Error",
            "party": f"Groq Extraction Failed: {str(e)}", "seller": "N/A", "amount": 0.0, "txDirection": "Debit"
        }]
# app.py
import streamlit as st
import os
import pandas as pd
from extractor import extract_raw_text, classify_and_parse
from matcher import clean_and_resolve_party

st.set_page_config(page_title="FinLedger Dashboard", layout="wide")


st.title("🗂️ FinLedger Dashboard")
st.caption("AI-powered extraction, classification, and party-wise ledger generation across your financial documents.")

if "ledger_entries" not in st.session_state:
    st.session_state.ledger_entries = []
if "seen_fingerprints" not in st.session_state:
    st.session_state.seen_fingerprints = set()

# File Uploader Interface Widget Section
uploaded_files = st.sidebar.file_uploader("Upload Financial Files", type=["pdf", "csv", "xlsx" ], accept_multiple_files=True)

if st.sidebar.button("⚙️ Reset System Database"):
    st.session_state.ledger_entries = []
    st.session_state.seen_fingerprints = set()
    st.rerun()

if uploaded_files:
    if st.sidebar.button("🚀 Process Documents"):
        for uploaded_file in uploaded_files:
            temp_path = os.path.join("data", uploaded_file.name)
            if not os.path.exists("data"): os.makedirs("data")
            with open(temp_path, "wb") as f: f.write(uploaded_file.getbuffer())
            
            raw_text = extract_raw_text(temp_path)
            if not raw_text or not raw_text.strip(): 
                continue
            
            extracted_items = classify_and_parse(raw_text)
            
            for item in extracted_items:
                final_party = clean_and_resolve_party(item["party"])
                
                # Check semantic fingerprint parameters for duplicate entry safety
                fingerprint = f"{item['date']}_{final_party}_{item['amount']}"
                if fingerprint in st.session_state.seen_fingerprints:
                    continue
                st.session_state.seen_fingerprints.add(fingerprint)
                
                st.session_state.ledger_entries.append({
                    "Date": item["date"],
                    "Original Party Name": item["party"],
                    "Normalized Party": final_party,
                    "Amount": item["amount"],
                    "Type": item["documentType"],
                    "Invoice No": item["invoiceNo"],
                    "Direction": item.get("txDirection", "Debit")
                })
            if os.path.exists(temp_path): os.remove(temp_path)
        st.success("Documents digested completely!")

# Render Analytics KPIs if entries exist
if st.session_state.ledger_entries:
    df = pd.DataFrame(st.session_state.ledger_entries)
    
    # Calculate balance aggregates to fill metric cards
    total_in = df[df["Direction"] == "Credit"]["Amount"].sum()
    total_out = df[df["Direction"] == "Debit"]["Amount"].sum()
    net_position = total_in - total_out
    
    # Display Summary KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Ingested Records", len(df))
    col2.metric("Identified Parties", len(df["Normalized Party"].unique()))
    col3.metric("Net Position Vol", f"₹{net_position:,.2f}")
    col4.metric("Total Debits Outflow", f"₹{total_out:,.2f}")
    
    tab1, tab2 = st.tabs(["📊 Transactions Master Log", "📖 Rolled-Up Party Ledgers"])
    
    with tab1:
        st.subheader("All Extracted Rows Across Documents")
        st.dataframe(df[["Date", "Normalized Party", "Original Party Name", "Type", "Invoice No", "Amount", "Direction"]], use_container_width=True)
        
    with tab2:
        selected_party = st.selectbox("Select Target Ledger View", df["Normalized Party"].unique())
        party_df = df[df["Normalized Party"] == selected_party]
        
        # Display rolled-up totals for chosen ledger account profile
        st.table(party_df[["Date", "Type", "Invoice No", "Amount", "Direction"]])
        p_debit = party_df[party_df["Direction"] == "Debit"]["Amount"].sum()
        p_credit = party_df[party_df["Direction"] == "Credit"]["Amount"].sum()
        
        st.write(f"**Total Debits:** ₹{p_debit:,.2f} | **Total Credits:** ₹{p_credit:,.2f}")
else:
    st.info("Upload financial documents through the sidebar configuration workspace to run the engine layers.")
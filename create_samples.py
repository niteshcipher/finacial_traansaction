# # create_samples.py
# import os
# import pandas as pd
# from reportlab.lib.pagesizes import letter
# from reportlab.pdfgen import canvas

# DATA_DIR = "data"
# if not os.path.exists(DATA_DIR):
#     os.makedirs(DATA_DIR)

# def generate_csv_sample():
#     """Generates a mock transaction CSV file."""
#     data = {
#         "Transaction Date": ["12-Jan-2026", "14-Jan-2026", "14-Jan-2026", "20-Jan-2026"],
#         "Description": [
#             "IMPS/999/RAHUL TRADERS PVT LTD Payment",
#             "ONLINE ACC/AMAZON WEB SERVICES SEATTLE",
#             "IMPS/999/RAHUL TRADERS PVT LTD Payment",  # Intentional duplicate
#             "SWIGGY BUSINESS MEALS BANGALORE"
#         ],
#         "Amount": ["5000.00", "120.00", "5000.00", "450.00"],
#         "Type": ["Debit", "Debit", "Debit", "Debit"]
#     }
#     df = pd.DataFrame(data)
#     csv_path = os.path.join(DATA_DIR, "sample_invoice.csv")
#     df.to_csv(csv_path, index=False)
#     print(f"Created: {csv_path}")

# def generate_pdf_sample():
#     """Generates a mock digital financial PDF statement."""
#     pdf_path = os.path.join(DATA_DIR, "sample_statement.pdf")
#     c = canvas.Canvas(pdf_path, pagesize=letter)
    
#     # Writing text content exactly like a layout from an invoicing system
#     c.setFont("Helvetica-Bold", 16)
#     c.drawString(50, 750, "TAX INVOICE / TRANSACTION STATEMENT")
    
#     c.setFont("Helvetica", 10)
#     c.drawString(50, 730, "Statement Date: 22-Jan-2026")
#     c.drawString(50, 715, "Account Profile ID: ACT-88492")
#     c.drawString(50, 700, "-" * 100)
    
#     # Transaction rows
#     c.drawString(50, 670, "Date: 15-JAN-2026")
#     c.drawString(150, 670, "Vendor: RAHUL TRADERS INC CORP")
#     c.drawString(400, 670, "Total Due: USD 8500")
    
#     c.drawString(50, 640, "Date: 18-JAN-2026")
#     c.drawString(150, 640, "Vendor: HDFC BANK CHG")
#     c.drawString(400, 640, "Total Due: INR 750")
    
#     c.drawString(50, 610, "-" * 100)
#     c.save()
#     print(f"Created: {pdf_path}")

# if __name__ == "__main__":
#     print("Generating mock financial test files...")
#     generate_csv_sample()
#     generate_pdf_sample()
#     print("✨ Your 'data/' folder is populated! Ready to run main.py.")
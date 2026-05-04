import os
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import dotenv

# Load .env
dotenv.load_dotenv()

json_key = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
sheet_name = os.getenv("GOOGLE_SHEET_NAME")

# Define scope
scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

# Authorize client
creds = ServiceAccountCredentials.from_json_keyfile_name(json_key, scope)
client = gspread.authorize(creds)

# Open sheet
sheet = client.open(sheet_name).sheet1

# Print headers
print("Headers:", sheet.row_values(1))

# Add a test row
sheet.append_row([1, "HYD", "DEL", "2025-10-01", 12000, "+91XXXXXXXXXX", "", "", ""])
print("✅ Added test row to Google Sheet")

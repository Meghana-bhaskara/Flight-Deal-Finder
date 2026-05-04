import os
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import dotenv

dotenv.load_dotenv()

def get_sheet():
    json_key = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
    sheet_name = os.getenv("GOOGLE_SHEET_NAME")

    scope = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]

    creds = ServiceAccountCredentials.from_json_keyfile_name(json_key, scope)
    client = gspread.authorize(creds)
    return client.open(sheet_name).sheet1

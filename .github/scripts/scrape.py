import json
import sys
import requests
import gspread
from oauth2client.service_account import ServiceAccountCredentials

query = sys.argv[1]  # Keyword passed from GitHub Actions

# Authenticate with Google Sheets
creds_json = json.loads(os.environ["GOOGLE_SHEETS_KEY"])
scope = ["https://spreadsheets.google.com/feeds",
         "https://www.googleapis.com/auth/drive"]

creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_json, scope)
gc = gspread.authorize(creds)

# Open the Google Sheet
sheet = gc.open("Unified Case Law Database").sheet1


# -------------------------------
# 1️⃣  SEARCH HUDOC
# -------------------------------
hudoc_url = f"https://hudoc.echr.coe.int/app/query/results?query=contents:(%22{query}%22)&lang=eng&format=json"
hudoc_data = requests.get(hudoc_url).json()

hudoc_results = []
if "results" in hudoc_data:
    for item in hudoc_data["results"]:
        hudoc_results.append([
            "HUDOC",
            item.get("Title", ""),
            item.get("AppNo", ""),
            "ECtHR",
            item.get("JudgmentDate", ""),
            item.get("DocUrl", ""),
            item.get("Conclusion", ""),
            query
        ])


# -------------------------------
# 2️⃣  SEARCH EUR-LEX
# -------------------------------
eurlex_url = f"https://eur-lex.europa.eu/EURLexWebService?request=search&lang=en&query={query}&type=advanced&format=json"
eurlex_data = requests.get(eurlex_url).json()

eurlex_results = []
if "results" in eurlex_data:
    for item in eurlex_data["results"]:
        eurlex_results.append([
            "EUR-Lex",
            item.get("title", ""),
            item.get("celex", ""),
            "EU",
            item.get("date", ""),
            item.get("uri", ""),
            "",
            query
        ])


# Write new rows to Google Sheet
rows = hudoc_results + eurlex_results
if rows:
    sheet.append_rows(rows)


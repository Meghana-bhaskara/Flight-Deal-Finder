import os
import dotenv
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from amadeus import Client, ResponseError
from datetime import datetime

# Load .env
dotenv.load_dotenv()

# Amadeus client
amadeus = Client(
    client_id=os.getenv("AMADEUS_API_KEY"),
    client_secret=os.getenv("AMADEUS_API_SECRET")
)

# Google Sheets setup
json_key = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
sheet_name = os.getenv("GOOGLE_SHEET_NAME")

scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]
creds = ServiceAccountCredentials.from_json_keyfile_name(json_key, scope)
client = gspread.authorize(creds)
sheet = client.open(sheet_name).sheet1


def search_cheapest_oneway(from_iata, to_iata, departure_date, max_budget):
    try:
        response = amadeus.shopping.flight_offers_search.get(
            originLocationCode=from_iata,
            destinationLocationCode=to_iata,
            departureDate=departure_date,
            adults=1,
            currencyCode=os.getenv("CURRENCY", "INR"),
            max=1
        )
        results = response.data
        if not results:
            return None
        flight = results[0]
        price = float(flight["price"]["total"])
        if price <= float(max_budget):
            return {
                "price": price,
                "currency": flight["price"]["currency"],
                "deal_url": f"https://www.google.com/flights?hl=en#flt={from_iata}.{to_iata}.{departure_date}"
            }
        return {"price": price, "currency": flight["price"]["currency"]}
    except ResponseError as error:
        print("❌ API error:", error)
        return None


def main():
    rows = sheet.get_all_records()
    headers = sheet.row_values(1)

    for idx, row in enumerate(rows, start=2):  # start=2 because row 1 is header
        from_iata = row["from_iata"]
        to_iata = row["to_iata"]
        date_from = row["date_from"]
        max_budget = row["max_budget"]

        if not from_iata or not to_iata or not date_from or not max_budget:
            continue

        print(f"🔎 Checking {from_iata} → {to_iata} on {date_from}")

        result = search_cheapest_oneway(from_iata, to_iata, date_from, max_budget)

        if result:
            updates = {
                "last_checked": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "last_price": result["price"],
                "deal_url": result.get("deal_url", "")
            }
            for col, val in updates.items():
                if col not in headers:
                    headers.append(col)
                    sheet.update_cell(1, len(headers), col)
                col_index = headers.index(col) + 1
                sheet.update_cell(idx, col_index, str(val))
            print(f"✅ Updated {from_iata} → {to_iata} with price {result['price']}")
        else:
            print(f"❌ No results for {from_iata} → {to_iata}")


if __name__ == "__main__":
    main()

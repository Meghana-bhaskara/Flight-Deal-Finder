import os
import dotenv
from amadeus import Client, ResponseError

dotenv.load_dotenv()

amadeus = Client(
    client_id=os.getenv("AMADEUS_API_KEY"),
    client_secret=os.getenv("AMADEUS_API_SECRET")
)

try:
    # Search cheapest flights HYD -> DEL
    response = amadeus.shopping.flight_offers_search.get(
        originLocationCode='HYD',
        destinationLocationCode='DEL',
        departureDate='2025-10-01',
        adults=1,
        currencyCode=os.getenv("CURRENCY", "INR")
    )
    results = response.data
    if results:
        cheapest = results[0]
        price = cheapest['price']['total']
        print("✅ Cheapest flight found:")
        print("Price:", price)
        print("From HYD → DEL on 2025-10-01")
    else:
        print("❌ No flights found")
except ResponseError as error:
    print("Error:", error)

from amadeus import Client, ResponseError
import os, dotenv

dotenv.load_dotenv()

amadeus = Client(
    client_id=os.getenv("AMADEUS_API_KEY"),
    client_secret=os.getenv("AMADEUS_API_SECRET")
)

def city_to_iata(city_name):
    """Convert city name to IATA code using Amadeus Locations API"""
    try:
        response = amadeus.reference_data.locations.get(
            keyword=city_name,
            subType='CITY'
        )
        locations = response.data
        if locations:
            return locations[0]['iataCode']
        return None
    except ResponseError as error:
        print("❌ Error fetching IATA code:", error)
        return None


def search_cheapest_oneway(from_iata, to_iata, departure_date, adults=1, currency="INR"):
    """Search cheapest one-way flight"""
    try:
        response = amadeus.shopping.flight_offers_search.get(
            originLocationCode=from_iata,
            destinationLocationCode=to_iata,
            departureDate=departure_date,
            adults=adults,
            currencyCode=currency,
            max=1
        )
        results = response.data
        if not results:
            return None
        flight = results[0]
        return {
            "price": flight["price"]["total"],
            "currency": flight["price"]["currency"],
            "origin": from_iata,
            "destination": to_iata,
            "departure_date": departure_date,
            "deal_url": f"https://www.google.com/flights?hl=en#flt={from_iata}.{to_iata}.{departure_date}"
        }
    except ResponseError as error:
        print("❌ Amadeus API error:", error)
        return None

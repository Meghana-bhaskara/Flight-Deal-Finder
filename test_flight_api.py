from flight_api import search_cheapest_oneway

result = search_cheapest_oneway("HYD", "DEL", "2025-10-01")
if result:
    print("✅ Cheapest Flight:")
    print(result)
else:
    print("❌ No results")

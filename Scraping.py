import requests
import pandas as pd
import time

API_KEY = "8ce839bce99d8ea23dec2d35e71c44aa413500319c4f76d6af8725224e257a1b"
LATITUDE = -6.181988
LONGITUDE = 106.834091

CATEGORIES = {
    "restaurant": "Resto & Cafe",
    "cafe": "Resto & Cafe",
    "hospital": "Kesehatan",
    "clinic": "Kesehatan",
    "school": "Pendidikan",
    "university": "Pendidikan"
}

all_data = []

for jenis, kategori in CATEGORIES.items():
    print(f"\n🔍 Mengambil data: {jenis} ({kategori})")

    start = 0
    while True:
        print(f"  • Mengambil halaman start={start}")
        params = {
            "engine": "google_maps",
            "q": jenis,
            "type": "search",
            "ll": f"@{LATITUDE},{LONGITUDE},14z",
            "hl": "id",
            "start": start,
            "api_key": API_KEY
        }

        response = requests.get("https://serpapi.com/search", params=params)
        results = response.json()
        places = results.get("local_results", [])

        if not places:
            print(f"  ❌ Tidak ada hasil lagi di halaman start={start}")
            break

        for place in places:
            all_data.append({
                "name": place.get("title"),
                "site": place.get("website"),
                "subtypes": ", ".join(place.get("type", [])) if isinstance(place.get("type"), list) else place.get("type"),
                "category": kategori,
                "type": jenis,
                "phone": place.get("phone"),
                "full_address": place.get("address"),
                "latitude": place.get("gps_coordinates", {}).get("latitude"),
                "longitude": place.get("gps_coordinates", {}).get("longitude"),
                "rating": place.get("rating"),
                "reviews": place.get("reviews"),
                "status": place.get("status")
            })

        start += 20
        time.sleep(2)  # Penting untuk menghindari ban / limit

# Simpan ke Excel
df = pd.DataFrame(all_data)
df.to_excel("places_jakarta_pusat_full.xlsx", index=False)
print("\n✅ Selesai! Data disimpan ke 'places_jakarta_pusat_full.xlsx'")

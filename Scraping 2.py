import pandas as pd
import requests
import time
import logging

# Logging
logging.basicConfig(filename='scraper_log.txt', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s', 
                    filemode='a')

API_KEY = "493ab5537ec06f0098bc2e78c210b08b77b60515e193cfbd6ecfe97c33a5c8c1"

def search_coordinates(query, lat=None, lon=None, retry_count=3):
    params = {
        "engine": "google_maps",
        "q": query,
        "type": "search",
        "hl": "id",
        "api_key": API_KEY
    }
    if lat and lon:
        params["ll"] = f"@{lat},{lon},14z"
    
    for attempt in range(retry_count):
        try:
            response = requests.get("https://serpapi.com/search", params=params)
            response.raise_for_status()
            results = response.json()
            places = results.get("local_results", [])
            if places:
                coords = places[0].get("gps_coordinates", {})
                return coords.get("latitude"), coords.get("longitude")
        except Exception as e:
            logging.error(f"Error on '{query}', attempt {attempt+1}: {e}")
        time.sleep(2 * (attempt + 1))
    return None, None

# Load data
excel_path = r"C:\Users\RIRIIII\Documents\PROGRAM\CODE\KDMP.xlsx"
df = pd.read_excel(excel_path, sheet_name="KDMP")

# Filter: PIC = CERIA, WITEL = PRIANGAN
df_target = df[
    (df["PIC"].str.upper() == "CERIA") &
    (df["WITEL"].str.upper() == "BANDUNG") &
    (
        (df["TIKOR DESA"].isna()) | 
        (df["TIKOR DESA"] == "") | 
        (df["TIKOR DESA"].str.contains("INVALID|INALID", na=False, case=False))
    )
].copy()

print(f"📍 Total target rows for Ceria in BANDUNG: {len(df_target)}")

# Limit batch
df_batch = df_target.head(200)

# Process
for idx, row in df_batch.iterrows():
    print(f"\n🔎 Processing: {row['Nama Koperasi']}")
    lat = row.get("Latitude") if pd.notna(row.get("Latitude")) else None
    lon = row.get("Longitude") if pd.notna(row.get("Longitude")) else None

    # Step 1: Search koperasi
    q1 = f"{row['Nama Koperasi']} {row['Alamat']} {row['Desa']} {row['Kecamatan']} {row['Kabupaten/Kota']} {row['Provinsi']}"
    lat_new, lon_new = search_coordinates(q1, lat, lon)
    if lat_new and lon_new:
        df.loc[idx, "TIKOR DESA"] = f"{lat_new}, {lon_new}"
        df.loc[idx, "KETERANGAN"] = "KOPERASI"
        print(f"  ✅ Koperasi found: {lat_new}, {lon_new}")
        continue

    # Step 2: Search kantor desa
    q2 = f"Kantor Desa {row['Desa']} {row['Kecamatan']} {row['Kabupaten/Kota']} {row['Provinsi']}"
    print(f"  ❌ Not found, trying Kantor Desa: {q2}")
    lat_new, lon_new = search_coordinates(q2, lat, lon)
    if lat_new and lon_new:
        df.loc[idx, "TIKOR DESA"] = f"{lat_new}, {lon_new}"
        df.loc[idx, "KETERANGAN"] = "KANTOR DESA"
        print(f"  🏡 Kantor Desa found: {lat_new}, {lon_new}")
        continue

    # Step 3: Fallback ke titik tengah desa
    q3 = f"{row['Desa']} {row['Kecamatan']} {row['Kabupaten/Kota']} {row['Provinsi']}"
    print(f"  ❌ Kantor Desa not found, trying Desa: {q3}")
    lat_new, lon_new = search_coordinates(q3, lat, lon)
    if lat_new and lon_new:
        df.loc[idx, "TIKOR DESA"] = f"{lat_new}, {lon_new}"
        df.loc[idx, "KETERANGAN"] = "TENGAH DESA"
        print(f"  📌 Titik desa ditemukan: {lat_new}, {lon_new}")
        continue

    # Step 4: Total fail
    df.loc[idx, "TIKOR DESA"] = ""
    df.loc[idx, "KETERANGAN"] = "TIDAK ADA"
    print(f"  🚫 Tidak ditemukan apapun.")

    time.sleep(2)

# Save result
output_path = r"C:\Users\RIRIIII\Downloads\KDMP_UPDATED_BANDUNG_CERIA.xlsx"
df.to_excel(output_path, index=False)
print(f"\n✅ Selesai! Data disimpan ke '{output_path}'")



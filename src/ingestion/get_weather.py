# CODE:33  Weather data for the 20 markets
"""Download daily rainfall and temperature from the free Open-Meteo archive (no key needed).

The values are reanalysis estimates (ERA5 family) for each city, not weather-station readings.
Usage: python get_weather.py <output folder>
"""
import sys
import time
from pathlib import Path

import pandas as pd
import requests

CITIES = ["Bahawalnagar", "Bahawalpur", "Dera Ghazi Khan", "Faisalabad", "Gujranwala", "Jhang", "Kasur",
          "Khanewal", "Lahore", "Multan", "Muzaffargarh", "Okara", "Rahim Yar Khan", "Rawalpindi",
          "Sahiwal", "Sargodha", "Sheikhupura", "Sialkot", "Toba Tek Singh", "Vehari"]
# The map service spells this city differently; the usual spelling matches a village near Khanewal
SEARCH_NAME = {"Sheikhupura": "Shekhupura"}
START, END = "2023-01-01", "2026-07-31"
out = Path(sys.argv[1])


def get(url, params):
    for attempt in range(4):
        r = requests.get(url, params=params, timeout=30)
        if r.status_code == 429:          # too many requests: wait and try again
            time.sleep(8 * (attempt + 1))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("Open-Meteo is still limiting requests: " + r.text[:200])


places, frames = [], []
for city in CITIES:
    hits = get("https://geocoding-api.open-meteo.com/v1/search",
               {"name": SEARCH_NAME.get(city, city), "count": 10, "countryCode": "PK"}).get("results", [])
    hits = [h for h in hits if h.get("country_code") == "PK" and h.get("admin1") == "Punjab"]
    if not hits:
        raise RuntimeError("No Punjab match for " + city)
    place = max(hits, key=lambda h: h.get("population") or 0)
    places.append({"market": city, "matched_name": place["name"], "district": place.get("admin2"), "latitude": place["latitude"],
                   "longitude": place["longitude"], "population": place.get("population")})

for p in places:
    d = get("https://archive-api.open-meteo.com/v1/archive",
            {"latitude": p["latitude"], "longitude": p["longitude"], "start_date": START, "end_date": END,
             "daily": "precipitation_sum,temperature_2m_mean", "timezone": "Asia/Karachi"})["daily"]
    frames.append(pd.DataFrame({"market": p["market"], "date": d["time"], "rain_mm": d["precipitation_sum"],
                                "temp_mean_c": d["temperature_2m_mean"]}))
    time.sleep(0.5)

out.mkdir(parents=True, exist_ok=True)
pd.DataFrame(places).to_csv(out / "market_locations.csv", index=False)
w = pd.concat(frames, ignore_index=True)
w.to_csv(out / "weather_daily.csv", index=False)
print(pd.DataFrame(places).to_string())
print(w.shape, w.isna().sum().to_dict(), w.date.min(), w.date.max())
print(w.describe())

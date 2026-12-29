# CODE:33  Combine crop prices, petrol prices and weather
"""Build one clean table: one row per market, crop and day. The raw file is never changed.

A price is marked suspicious when it is more than 3 times, or less than one third of, the usual
price of that crop. The usual price is the median of the daily medians over all markets for that
day and the 2 days before, so a real rise in every market is kept and no future information is used.
Usage: python build_dataset.py <project folder>
"""
import sys
from pathlib import Path

import pandas as pd

root = Path(sys.argv[1])
NAMES = {"DGKHAN": "Dera Ghazi Khan", "TTSingh": "Toba Tek Singh", "RahimYarKhan": "Rahim Yar Khan",
         "BahawalPur": "Bahawalpur", "BahawalNagar": "Bahawalnagar", "MuzafarGhar": "Muzaffargarh"}
raw = pd.read_csv(root / "amis_mandi_prices_raw.csv")
df = pd.DataFrame({
    "market": raw["textbox3"].str.replace("View Graph", "", regex=False).str.strip().replace(NAMES),
    "crop": raw["CropNameUrdu"].str.strip(),
    "date": pd.to_datetime(raw["Date"], format="%d-%B-%Y"),
    "price": pd.to_numeric(raw["textbox2"].str.replace(",", "", regex=False)),
}).sort_values(["market", "crop", "date"]).reset_index(drop=True)

# Median price of each crop over all markets on each day, then the middle of the last 3 days
daily = df.groupby(["crop", "date"])["price"].median().unstack("crop").sort_index()
usual = daily.rolling("3D", min_periods=1).median().stack().rename("usual_price").reset_index()
df = df.merge(usual, on=["crop", "date"], how="left", validate="m:1")
ratio = df["price"] / df["usual_price"]
df["suspicious"] = (ratio > 3) | (ratio < 1 / 3)
df = df.drop(columns="usual_price")

weather = pd.read_csv(root / "data/external_weather/weather_daily.csv", parse_dates=["date"]).sort_values(["market", "date"])
g = weather.groupby("market")["rain_mm"]
weather["rain_7d_mm"] = g.transform(lambda s: s.rolling(7, min_periods=1).sum()).round(2)
weather["rain_30d_mm"] = g.transform(lambda s: s.rolling(30, min_periods=1).sum()).round(2)
petrol = pd.read_csv(root / "data/external_fuel/petrol_daily.csv", parse_dates=["date"])[["date", "petrol_pkr_litre"]]

full = (df.merge(petrol, on="date", how="left", validate="m:1")
          .merge(weather, on=["market", "date"], how="left", validate="m:1"))
assert len(full) == len(raw), "rows changed during the join"
full.insert(3, "year", full["date"].dt.year)
full.insert(4, "month", full["date"].dt.strftime("%Y-%m"))
(root / "data/processed").mkdir(parents=True, exist_ok=True)
full.to_csv(root / "data/processed/agri_clean.csv", index=False)
print("Rows:", len(full), "| Prices:", full["price"].notna().sum(), "| Suspicious:", int(full["suspicious"].sum()))
print(full.isna().sum().to_dict())
print(full.groupby("crop")["suspicious"].sum().to_dict())
ok = full[~full["suspicious"]]
print("Range of the prices kept:")
print(ok.groupby("crop")["price"].agg(["min", "max"]))
print(full[full["suspicious"]].nlargest(5, "price")[["market", "crop", "date", "price"]])
print(full[full["suspicious"]].nsmallest(5, "price")[["market", "crop", "date", "price"]])

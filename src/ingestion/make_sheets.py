# CODE:33  Step 1.6
"""Make two 500-row CSV files for Google Sheets (option B: two years of the dataset).

Each row is one market on one day. The column crops_priced lists every crop that
had a price that day, separated by commas. Nothing is simulated.

Usage: python make_sheets.py <raw csv> <output folder>
"""
import sys
from pathlib import Path

import pandas as pd

raw_file, out_folder = Path(sys.argv[1]), Path(sys.argv[2])
raw = pd.read_csv(raw_file)

# 1. Give the columns clear names and proper types
df = pd.DataFrame({
    "market": raw["textbox3"].str.replace("View Graph", "", regex=False).str.strip(),
    "crop": raw["CropNameUrdu"].str.strip(),
    "date": pd.to_datetime(raw["Date"], format="%d-%B-%Y"),
    "price": pd.to_numeric(raw["textbox2"].astype("string").str.replace(",", "")),
})

# 2. Keep rows that have a price, then make one row per market and day
priced = df.dropna(subset=["price"]).sort_values(["market", "date", "crop"])
days = priced.groupby(["market", "date"]).agg(
    crops_priced=("crop", ", ".join),
    crop_count=("crop", "count"),
).reset_index()

# 3. Add the onion price (blank when onion had no price that day)
onion = priced.loc[priced["crop"] == "Onion", ["market", "date", "price"]]
days = days.merge(onion.rename(columns={"price": "onion_price"}), how="left", on=["market", "date"])

# 4. Save 500 random rows for each year; random_state=7 gives the same rows every time
out_folder.mkdir(parents=True, exist_ok=True)
for year in (2024, 2025):
    part = days[days["date"].dt.year == year].sample(500, random_state=7).sort_values(["date", "market"])
    part.to_csv(out_folder / f"sheet_{year}.csv", index=False)
    print(year, "rows:", len(part), "| markets:", part["market"].nunique(),
          "| blank onion prices:", part["onion_price"].isna().sum())

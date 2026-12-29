# CODE:33  Steps 3.3, 3.5, 3.6 and 3.7 - prepare the tables for BigQuery (works without a Google account)
"""Usage: python prepare_bigquery.py <project folder>    Output: data/processed/bigquery/*.csv
quantity is SIMULATED (1 to 100, seed 7), so the column is called sim_quantity."""
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(sys.argv[1]); out = root / "data/processed/bigquery"; out.mkdir(parents=True, exist_ok=True)
now = datetime.now(timezone.utc).replace(microsecond=0)

# 3.3: 600 transactions, split into one transaction table and two lookup tables
d = pd.read_csv(root / "data/processed/agri_clean.csv", parse_dates=["date"])
d = d[d["price"].notna() & ~d["suspicious"] & (d["year"] == 2025)].sample(600, random_state=7).sort_values(["date", "market", "crop"])
d["sim_quantity"] = np.random.default_rng(7).integers(1, 101, len(d))
flat = d[["date", "market", "crop", "price", "sim_quantity"]].reset_index(drop=True)
flat.insert(0, "transaction_id", range(1, len(flat) + 1))
flat.to_csv(out / "transactions_for_google_sheet.csv", index=False)

places = pd.read_csv(root / "data/external_weather/market_locations.csv")[["market", "district", "latitude", "longitude"]]
markets = places.sort_values("market").reset_index(drop=True); markets.insert(0, "market_id", range(1, len(markets) + 1))
crops = pd.DataFrame({"crop": sorted(flat["crop"].unique())}); crops.insert(0, "crop_id", range(1, len(crops) + 1))
crops["crop_type"] = crops["crop"].map(lambda c: "grain" if c in ("Wheat", "Maize", "Rice (IRRI)") else "vegetable")
fact = (flat.merge(markets[["market", "market_id"]], on="market", validate="m:1").merge(crops[["crop", "crop_id"]], on="crop", validate="m:1")
        [["transaction_id", "date", "market_id", "crop_id", "price", "sim_quantity"]].drop_duplicates("transaction_id").sort_values("transaction_id"))
for name, t in {"transactions": fact, "markets": markets, "crops": crops}.items():
    t = t.drop_duplicates(); t["load_data"] = now; t.to_csv(out / f"{name}.csv", index=False); print(f"{name:14} rows: {len(t)}")

# 3.5: combine the two sheets from step 1.6
a, b = (pd.read_csv(root / f"data/sample/sheet_{y}.csv") for y in (2024, 2025))
for t, y in ((a, 2024), (b, 2025)):
    t.columns = t.columns.str.strip().str.lower().str.replace(" ", "_"); t["source_year"] = y
both = pd.concat([a, b], ignore_index=True)
print("Sheets:", len(a), "+", len(b), "=", len(both), "| match:", len(a) + len(b) == len(both), "| missing:", int(both.isna().sum().sum()))

# 3.6: clean
changes = {"duplicates removed": int(both.duplicated().sum())}
both = both.drop_duplicates()
both["market"] = both["market"].str.strip().replace({"DGKHAN": "Dera Ghazi Khan", "TTSingh": "Toba Tek Singh", "RahimYarKhan": "Rahim Yar Khan",
    "BahawalPur": "Bahawalpur", "BahawalNagar": "Bahawalnagar", "MuzafarGhar": "Muzaffargarh"})
changes["market names corrected"] = int((both["market"] != pd.concat([a, b], ignore_index=True).loc[both.index, "market"]).sum())
both["date"] = pd.to_datetime(both["date"])
both["onion_price_filled"] = both["onion_price"].isna()             # marks the filled values, so they are never mistaken for real prices
both["onion_price"] = both["onion_price"].fillna(both.groupby("source_year")["onion_price"].transform("median"))
changes["onion prices filled with the median of the year"] = int(both["onion_price_filled"].sum())
print("Changes:", changes)

# 3.7: split and explode the comma-separated crops
long = both.assign(crop=both["crops_priced"].str.split(",")).explode("crop"); long["crop"] = long["crop"].str.strip()
print("Rows before exploding:", len(both), "| after:", len(long), "| sum of crop_count:", int(both["crop_count"].sum()))
assert len(long) == both["crop_count"].sum()
long = long.drop(columns="crops_priced"); long["load_data"] = now; long.to_csv(out / "survey_exploded.csv", index=False)

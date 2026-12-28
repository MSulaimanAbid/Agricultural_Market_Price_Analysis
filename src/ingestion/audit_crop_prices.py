"""Read-only audit of the crop-price CSV (Phase 1).

Usage: python src/ingestion/audit_crop_prices.py amis_mandi_prices_raw.csv
Prints facts calculated from the file. It never changes the file.
"""
import sys

import pandas as pd

raw = pd.read_csv(sys.argv[1], dtype=str, keep_default_na=False)
df = pd.DataFrame({
    "market": raw["textbox3"].str.replace("View Graph", "", regex=False).str.strip(),
    "crop": raw["CropNameUrdu"].str.strip(),
    "date": pd.to_datetime(raw["Date"], format="%d-%B-%Y"),
    "price": pd.to_numeric(raw["textbox2"].str.replace(",", "", regex=False), errors="coerce"),
})
pd.set_option("display.width", 200, "display.max_columns", 30, "display.max_rows", 200)

print("Rows:", len(df), "| dates:", df.date.min().date(), "to", df.date.max().date())
print("Blank prices:", df.price.isna().sum(), "| duplicate market+crop+date:",
      df.duplicated(["market", "crop", "date"]).sum())
print("\nPrice by crop\n", df.groupby("crop").price.describe(percentiles=[.01, .5, .99]).round(0))
print("\nBlank share by crop (%)\n", (df.price.isna().groupby(df.crop).mean() * 100).round(1))
print("\nPriced rows per market and crop\n", df.dropna().pivot_table(
    index="market", columns="crop", values="price", aggfunc="count", fill_value=0))
print("\nMedian price by crop and year\n", df.pivot_table(
    index="crop", columns=df.date.dt.year, values="price", aggfunc="median"))

# How far is each price from the median of all markets for that crop and month?
month_mid = df.groupby(["crop", df.date.dt.to_period("M")]).price.transform("median")
ratio = df.price / month_mid
odd = df.assign(ratio=ratio.round(2))[(ratio > 3) | (ratio < 1 / 3)]
print("\nPrices over 3x or under 1/3 of the crop's monthly median:", len(odd))
print(odd.groupby("crop").size())
print(odd.sort_values("ratio").iloc[[*range(min(8, len(odd))), *range(-min(8, len(odd)), 0)]])

# Gap between consecutive priced days: decides whether a 7-day target is possible
p = df.dropna().sort_values(["market", "crop", "date"])
gap = p.groupby(["market", "crop"]).date.diff().dt.days
print("\nDays between prices, by crop\n", gap.groupby(p.crop).describe(percentiles=[.5, .9, .99]).round(1))
future = p[["market", "crop", "date"]].assign(date=p.date - pd.Timedelta(days=7))
print("\nPriced rows with a price exactly 7 days later (%)\n",
      (p.merge(future, how="left", indicator=True)._merge.eq("both")
       .groupby(p.crop.values).mean() * 100).round(1))
print("\nWheat median, Apr-Jun by year\n", df[(df.crop == "Wheat") & df.date.dt.month.isin([4, 5, 6])]
      .groupby(df.date.dt.year).price.median())

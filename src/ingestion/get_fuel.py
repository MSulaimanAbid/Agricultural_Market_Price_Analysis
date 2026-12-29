# CODE:33  Petrol price history
"""Read the dated petrol price table published by PakWheels (secondary source, not OGRA/PSO).

Output 1: one row per announced price. Output 2: the price in force on every day.
Diesel is not in this table. Usage: python get_fuel.py <output folder>
"""
import html
import re
import sys
from pathlib import Path

import pandas as pd
import requests

URL = "https://www.pakwheels.com/petroleum-prices-in-pakistan"
out = Path(sys.argv[1])
page = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
page.raise_for_status()

table = next(t for t in re.findall(r"<table.*?</table>", page.text, re.S) if "Petrol Price (PKR)" in t)
rows = []
for r in re.findall(r"<tr.*?</tr>", table, re.S):
    cells = [html.unescape(re.sub("<[^>]+>", "", c)).replace("\xa0", " ").strip()
             for c in re.findall(r"<t[hd].*?</t[hd]>", r, re.S)]
    if len(cells) == 2 and cells[0] != "Date":
        rows.append(cells)

f = pd.DataFrame(rows, columns=["date_text", "petrol_pkr_litre"])
fixed = f["date_text"].str.replace("Apirl", "April").str.replace("Decenber", "December").str.replace(r",\s*", ", ", regex=True)
f["effective_date"] = pd.to_datetime(fixed, format="mixed", errors="coerce")
f["petrol_pkr_litre"] = pd.to_numeric(f["petrol_pkr_litre"], errors="coerce")
bad = f[f[["effective_date", "petrol_pkr_litre"]].isna().any(axis=1)]
if len(bad):
    raise SystemExit("Rows that could not be read:\n" + bad.to_string())
f = f.sort_values("effective_date").drop_duplicates("effective_date", keep="last")
f = f[f["effective_date"].between("2022-12-01", "2026-07-31")]

days = pd.DataFrame({"date": pd.date_range("2023-01-01", "2026-07-31")})
daily = pd.merge_asof(days, f[["effective_date", "petrol_pkr_litre"]], left_on="date", right_on="effective_date")
out.mkdir(parents=True, exist_ok=True)
f[["effective_date", "petrol_pkr_litre", "date_text"]].to_csv(out / "petrol_announcements.csv", index=False)
daily.to_csv(out / "petrol_daily.csv", index=False)
print("Announcements:", len(f), "| Days:", len(daily), "| Missing:", daily["petrol_pkr_litre"].isna().sum())
print(daily.groupby(daily["date"].dt.year)["petrol_pkr_litre"].agg(["min", "mean", "max"]).round(2))
gap = f["effective_date"].diff().dt.days
print("Longest gap between announcements (days):", int(gap.max()))

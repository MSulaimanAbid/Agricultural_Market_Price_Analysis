# CODE:33  Step 5.1 - split the 2026 data into 24 CSV files, sorted by date
"""Usage: python prepare_stream.py <features csv folder or file> <output folder>"""
import sys
from pathlib import Path

import pandas as pd

source, out = Path(sys.argv[1]), Path(sys.argv[2])
df = pd.read_csv(source, parse_dates=["date"]).sort_values(["date", "market", "crop"])
out.mkdir(parents=True, exist_ok=True)
size = -(-len(df) // 24)
for i in range(24):
    df.iloc[i * size:(i + 1) * size].to_csv(out / f"part_{i + 1:02d}.csv", index=False)
print("Rows:", len(df), "| Files:", len(list(out.glob("part_*.csv"))), "|", df["date"].min().date(), "to", df["date"].max().date())

# CODE:33  Are monthly crop prices linked with petrol prices and rainfall?
"""Correlation of the monthly % change in average price with the monthly % change in petrol price,
and with rainfall above or below normal for that month. A correlation is not proof of a cause.
Usage: python petrol_rain_links.py <project folder>"""
import sys
import pandas as pd

d = pd.read_csv(sys.argv[1] + "/data/processed/agri_clean.csv")
d = d[d["price"].notna() & ~d["suspicious"]]
m = d.groupby(["crop", "month"]).agg(price=("price", "mean"), petrol=("petrol_pkr_litre", "mean"), rain=("rain_mm", "mean")).reset_index()
rows = []
for crop, g in m.groupby("crop"):
    g = g.sort_values("month")
    price, petrol = g["price"].pct_change(), g["petrol"].pct_change()
    rain = g["rain"] - g.groupby(g["month"].str[5:])["rain"].transform("mean")
    rows.append({"crop": crop, "months": len(g), "petrol same month": price.corr(petrol), "petrol 1 month before": price.corr(petrol.shift(1)),
                 "petrol 2 months before": price.corr(petrol.shift(2)), "rain same month": price.corr(rain), "rain 1 month before": price.corr(rain.shift(1))})
print(pd.DataFrame(rows).round(2).to_string(index=False))

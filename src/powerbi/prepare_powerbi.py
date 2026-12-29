# CODE:33  Step 7.1 - make the Excel, CSV, JSON and MySQL files for Power BI
"""Needs HDFS running. Usage: python prepare_powerbi.py <project folder>    Output: data/processed/powerbi
sim_quantity uses the same rule as Part 2. sim_unit_cost is 75% to 95% of the price. Both are SIMULATED."""
import os
import sys
from pathlib import Path

os.environ.setdefault("PYSPARK_PYTHON", sys.executable); os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)
import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

root = Path(sys.argv[1]); out = root / "data/processed/powerbi"; out.mkdir(parents=True, exist_ok=True)
spark = (SparkSession.builder.appName("CODE33_powerbi").config("spark.driver.memory", "1g")
         .config("spark.sql.session.timeZone", "UTC").config("spark.ui.showConsoleProgress", "false").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")
s = (spark.read.parquet("hdfs://localhost:9000/user/SAM/agri/clean/prices").filter("price is not null and not suspicious")
     .withColumn("sim_quantity", F.expr("pmod(hash(market, crop, date), 100) + 1"))
     .withColumn("sim_unit_cost", F.round(F.col("price") * (75 + F.expr("pmod(hash(date, crop, market), 21)")) / 100, 2))
     .select("date", "market", "crop", "price", "sim_quantity", "sim_unit_cost", "rain_30d_mm", "temp_mean_c")
     .withColumn("date", F.col("date").cast("string")).orderBy("date", "market", "crop").toPandas())
spark.stop()
s.insert(0, "sale_id", range(1, len(s) + 1))
s.to_csv(out / "sales.csv", index=False)

markets = pd.read_csv(root / "data/external_weather/market_locations.csv")[["market", "district", "latitude", "longitude"]]
markets["country"] = "Pakistan"
markets.to_excel(out / "markets.xlsx", index=False, sheet_name="markets")
crops = pd.DataFrame({"crop": ["Maize", "Onion", "Potato Fresh", "Rice (IRRI)", "Tomato", "Wheat"], "crop_type": ["grain", "vegetable", "vegetable", "grain", "vegetable", "grain"]})
crops.to_json(out / "crops.json", orient="records", indent=2)

petrol = pd.read_csv(root / "data/external_fuel/petrol_announcements.csv")[["effective_date", "petrol_pkr_litre"]]
rows = ",\n".join(f"  ('{d}', {p})" for d, p in petrol.itertuples(index=False))
(root / "sql/mysql_petrol.sql").write_text(f"""-- CODE:33  Step 7.1 - MySQL table of petrol prices (source: PakWheels)
CREATE DATABASE IF NOT EXISTS agri;
USE agri;
DROP TABLE IF EXISTS petrol_prices;
CREATE TABLE petrol_prices (effective_date DATE PRIMARY KEY, petrol_pkr_litre DECIMAL(6,2) NOT NULL);
INSERT INTO petrol_prices VALUES
{rows};
SELECT COUNT(*) AS total_rows, MIN(effective_date) AS first_date, MAX(effective_date) AS last_date FROM petrol_prices;
""", encoding="utf-8")

rev, cost = s["price"] * s["sim_quantity"], s["sim_unit_cost"] * s["sim_quantity"]
print("Rows:", len(s), "| blanks:", int(s.isna().sum().sum()), "| markets:", s["market"].nunique(), "| crops:", s["crop"].nunique(), "| petrol rows:", len(petrol))
print("CHECK VALUES FOR POWER BI (all simulated except the average price)")
print(f"Units {s['sim_quantity'].sum():,} | Revenue {rev.sum():,.0f} | Expenses {cost.sum():,.0f} | Profit {rev.sum() - cost.sum():,.0f} | Average price {s['price'].mean():,.2f}")
pick = s[(s["market"] == "Lahore") & (s["crop"] == "Onion") & s["date"].between("2025-03-01", "2025-03-03")]
print(pick[["date", "price", "sim_quantity", "sim_unit_cost"]].to_string(index=False))
print("Profit of these three rows:", round(((pick["price"] - pick["sim_unit_cost"]) * pick["sim_quantity"]).sum(), 2))

# CODE:33  Step 4.8 - shared code of the two Gradio apps
"""Predict whether a crop price will increase, decrease or stay stable in 7 days.
Every request is written to logs/app_inputs.csv. Errors are written to logs/app_errors.log."""
import csv
import math
import os
import sys
import traceback
from datetime import datetime
from pathlib import Path

os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)
import gradio as gr
from pyspark.ml import PipelineModel
from pyspark.sql import SparkSession

LOGS = Path(__file__).resolve().parents[2] / "logs"
LABELS = ["Decrease", "Increase", "Stable"]
MARKETS = ["Bahawalnagar", "Bahawalpur", "Dera Ghazi Khan", "Faisalabad", "Gujranwala", "Jhang", "Kasur", "Khanewal", "Lahore", "Multan",
           "Muzaffargarh", "Okara", "Rahim Yar Khan", "Rawalpindi", "Sahiwal", "Sargodha", "Sheikhupura", "Sialkot", "Toba Tek Singh", "Vehari"]
CROPS = ["Maize", "Onion", "Potato Fresh", "Rice (IRRI)", "Tomato", "Wheat"]


def run(model_name, title, port):
    spark = (SparkSession.builder.appName("CODE33_app_" + model_name).config("spark.driver.memory", "1g")
             .config("spark.ui.showConsoleProgress", "false").getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")
    model = PipelineModel.load("hdfs://localhost:9000/user/SAM/agri/models/" + model_name)

    def predict(market, crop, month, price, avg_7d, avg_30d, petrol, petrol_change, rain_7d, rain_30d, temp):
        values = [market, crop, month, price, avg_7d, avg_30d, petrol, petrol_change, rain_7d, rain_30d, temp]
        try:
            if market not in MARKETS or crop not in CROPS:
                raise ValueError("Choose a market and a crop from the lists.")
            if any(v is None for v in values):
                raise ValueError("Fill in every box.")
            if not 500 <= price <= 40000 or not 500 <= avg_7d <= 40000 or not 500 <= avg_30d <= 40000:
                raise ValueError("Prices must be between Rs 500 and Rs 40,000.")
            if not 1 <= month <= 12 or rain_7d < 0 or rain_30d < rain_7d:
                raise ValueError("Month must be 1 to 12, and 30-day rain cannot be less than 7-day rain.")
            angle = 2 * math.pi * month / 12
            row = [(market, crop, float(price), float(avg_7d), float(avg_30d), (price / avg_7d - 1) * 100, (price / avg_30d - 1) * 100,
                    float(petrol), float(petrol_change), float(rain_7d), float(rain_30d), float(temp), math.sin(angle), math.cos(angle))]
            cols = ["market", "crop", "price", "avg_7d", "avg_30d", "change_7d_pct", "change_30d_pct", "petrol_pkr_litre", "petrol_change_30d",
                    "rain_7d_mm", "rain_30d_mm", "temp_mean_c", "month_sin", "month_cos"]
            r = model.transform(spark.createDataFrame(row, cols)).select("prediction", "probability").first()
            answer = f"{LABELS[int(r['prediction'])]}  (model probability {max(r['probability']):.0%})"
        except ValueError as e:
            answer = "Please check your input: " + str(e)
        except Exception:
            with open(LOGS / "app_errors.log", "a", encoding="utf-8") as f:
                f.write(datetime.now().isoformat() + "\n" + traceback.format_exc() + "\n")
            answer = "Something went wrong. The details were saved in logs/app_errors.log."
        with open(LOGS / "app_inputs.csv", "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([datetime.now().isoformat(timespec="seconds"), model_name, *values, answer])
        return answer

    gr.Interface(predict, [gr.Dropdown(MARKETS, label="Market", value="Lahore"), gr.Dropdown(CROPS, label="Crop", value="Onion"),
        gr.Number(7, label="Month (1-12)"), gr.Number(8000, label="Price today (Rs)"), gr.Number(7800, label="Average price, last 7 days"),
        gr.Number(7000, label="Average price, last 30 days"), gr.Number(336, label="Petrol price (Rs per litre)"),
        gr.Number(20, label="Petrol change in 30 days (Rs)"), gr.Number(5, label="Rain, last 7 days (mm)"),
        gr.Number(60, label="Rain, last 30 days (mm)"), gr.Number(31, label="Average temperature (C)")],
        gr.Textbox(label="Expected price movement in 7 days"), title="CODE:33 - " + title,
        description="Coursework model. It is right only a little more than half of the time, so do not use it for real buying or selling decisions.",
        flagging_mode="never", api_name="predict").launch(server_name="127.0.0.1", server_port=port)

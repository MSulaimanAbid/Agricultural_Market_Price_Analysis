# Agricultural Market Price Analytics in Pakistan: Examining the Effects of Fuel Prices and Weather

University Big Data Analytics project. It studies wholesale crop prices in Punjab markets and how
fuel prices and weather, especially rainfall, are **associated with** them.
See [PROJECT_PLAN.md](PROJECT_PLAN.md) for progress and [logs/project_log.csv](logs/project_log.csv) for the work log.

## Research questions
1. When fuel prices rise or fall, do crop prices tend to move in the same period or after a delay?
2. Do crop prices differ in months with higher or lower rainfall?
3. Are these relationships different for different crops and markets?
4. Do fuel and rainfall variables improve forecasts compared with crop-price history alone?

## Prediction targets
- **Regression:** fair-quality wholesale price 7 days ahead, if the data frequency supports it.
- **Classification:** 7-day price movement (Increase / Decrease / Stable). Threshold to be set before training.

## Data sources
| Data | Candidate source | Status |
|---|---|---|
| Crop prices | [Punjab AMIS](https://www.amis.pk/), through a [GitHub copy](https://github.com/MuhammadAliEjaz1/mandi-price-forecasting) | 97,896 rows; not compared with AMIS itself |
| Petrol prices | [PakWheels](https://www.pakwheels.com/petroleum-prices-in-pakistan) | Secondary source; no diesel |
| Rain and temperature | [Open-Meteo](https://open-meteo.com/) archive, CC BY 4.0 | Estimates for each city, not station readings |

## Known data gaps
The crop-price file has no quantity, cost or comments and does not state the price unit. Columns that start with
`sim_` or `dummy_` are simulated for coursework and are not real market data.

## How to run
From this folder, with HDFS running:
1. `python src/ingestion/get_weather.py data/external_weather`
2. `python src/ingestion/get_fuel.py data/external_fuel`
3. `python src/integration/build_dataset.py .`
4. Run notebooks 03, 04, 05 and 06 in this order. Later notebooks use files that earlier ones save in HDFS.
5. Apps: `python src/apps/app_logistic.py` and `python src/apps/app_forest.py`

## Environment
Native Windows with Python 3.11. Details: [reports/environment_report.md](reports/environment_report.md).

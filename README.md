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
| Crop prices | [Punjab AMIS](https://www.amis.pk/), through a [third-party prepared collection](https://github.com/MuhammadAliEjaz1/mandi-price-forecasting) | File on hand; origin and licence not yet verified |
| Petrol and diesel prices | To be chosen | Phase 1 |
| Rainfall and temperature | To be chosen | Phase 1 |

## Known data gaps
The crop-price file has no quantity/arrivals, unit cost, minimum/maximum price or comment field, and does not
state the price unit. Each gap needs a verified source or instructor approval. No simulated data is used so far.

## Environment
Native Windows with Python 3.11. Details: [reports/environment_report.md](reports/environment_report.md).

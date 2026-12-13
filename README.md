# Nesavu Online Shop Data Analysis

This project analyzes Nesavu's 2025 order data and checkout experiment, forecasts weekly orders, and fixes and tests the statistics helpers used in the analysis.

## Set up

Run these commands from the repository's root folder. Python 3.12 is recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The scripts use the CSV files in `data/` by default. To use a different input file, pass its path after the script name.

## Run the analyses

| Command | What it runs |
| --- | --- |
| `python analysis.py` | Cleans `data/orders.csv`, prints order KPIs and SQL summaries, and writes cleaned data and charts to `out/`. |
| `python abtest.py` | Analyzes `data/experiment.csv`, prints the checkout test results and device segment table. |
| `python forecast.py` | Fits and evaluates the weekly-orders forecast using `data/weekly_orders.csv`, then writes `out/forecast.png`. |

To run the automated test suite after installing the requirements:

```bash
python -m pytest
```

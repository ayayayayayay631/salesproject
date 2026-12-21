# Sales Dashboard

Python + Streamlit app to explore sales data from an Excel file:
date-range reports, store-wise data, product summary/detail, and analysis.

## Setup (once)

```bash
cd sales_project
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac / Linux
pip install -r requirements.txt
```

Put your Excel file at `data/sales_data.xlsx` (sheet name: `Sale Data`).

## Run

```bash
streamlit run ui/Home.py
```

The first start reads the Excel (a few seconds) and saves `data/sales_clean.parquet`.
Later starts are fast. If you replace the Excel file, the cache rebuilds by itself.

## Test

```bash
pytest -q
```

## Folder guide

| Path | What it does |
|---|---|
| `core/config.py` | File paths and column names (change here if Excel columns change) |
| `core/data_loader.py` | Reads and cleans Excel, adds Profit / Month / Weekday columns |
| `core/filters.py` | `filter_sales()`: date range, store, product, category, customer, payment, amount |
| `core/summaries.py` | KPIs and group-by reports (store, product, category, customer, ...) |
| `core/analysis.py` | Trends, top/bottom N, discount vs margin, insights |
| `ui/Home.py` | Home page |
| `ui/sidebar.py` | Filters shown on every page |
| `ui/components.py` | KPI cards, tables, charts, download buttons |
| `ui/pages/` | Overview, Data Table, Shop Wise, Product Wise, Analysis |
| `tests/` | Checks that the numbers are right |

Rule: code in `core/` never imports from `ui/`, so you can change the interface freely.

## Use the engine without the interface

```python
from core.data_loader import load_data
from core.filters import filter_sales
from core.summaries import kpis, store_summary

df = load_data()
march = filter_sales(df, "2025-03-01", "2025-03-31", stores="Gulberg Branch")
print(kpis(march))
print(store_summary(df))
```

## Definitions

- Net Sales = Amount - Discount + Tax (the `Net Amount` column)
- Profit = Net Sales - Cost
- Margin % = Profit / Net Sales

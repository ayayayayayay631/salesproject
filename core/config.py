"""Central settings: file paths and column names.

If your Excel columns are ever renamed, change them here only.
"""
from pathlib import Path

# ---------- Paths ----------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
EXPORT_DIR = BASE_DIR / "exports"

EXCEL_PATH = DATA_DIR / "sales_data.xlsx"
CLEAN_PATH = DATA_DIR / "sales_clean.parquet"   # created automatically
SHEET_NAME = "Sale Data"

# ---------- Original Excel columns ----------
STORE = "Store Name"
SALE_ID = "Sale ID"
DATE = "Sale Date"
CUSTOMER = "Customer Name"
PRODUCT_CODE = "Product Code"
PRODUCT = "Product Name"
CATEGORY = "Category"
RATE = "Rate"
QTY = "Quantity"
DISCOUNT = "Discount"
AMOUNT = "Amount"
TAX = "Tax"
NET = "Net Amount"
COST = "Cost"
MARGIN = "Margin%"
PAYMENT = "Mode of Payment"

# ---------- Columns added by data_loader ----------
PROFIT = "Profit"            # Net Amount - Cost
YEAR = "Year"
MONTH_NUM = "Month No"
MONTH = "Month"              # e.g. "2025-03" (sorts correctly)
QUARTER = "Quarter"          # e.g. "2025-Q1"
WEEKDAY = "Weekday"          # Monday ... Sunday

WEEKDAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday",
                 "Friday", "Saturday", "Sunday"]

# Columns shown when displaying raw transactions
DETAIL_COLUMNS = [
    DATE, SALE_ID, STORE, CUSTOMER, PRODUCT, CATEGORY, RATE, QTY,
    DISCOUNT, AMOUNT, TAX, NET, COST, PROFIT, MARGIN, PAYMENT,
]

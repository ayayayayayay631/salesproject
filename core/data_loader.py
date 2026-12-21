"""Load the Excel file once, clean it, and cache it as a fast parquet file."""
import pandas as pd

from core import config as C


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Trim spaces in text columns
    for col in [C.STORE, C.SALE_ID, C.CUSTOMER, C.PRODUCT_CODE,
                C.PRODUCT, C.CATEGORY, C.PAYMENT]:
        df[col] = df[col].astype(str).str.strip()

    # Dates
    df[C.DATE] = pd.to_datetime(df[C.DATE], errors="coerce")
    df = df.dropna(subset=[C.DATE])

    # Remove accidental duplicate sales
    df = df.drop_duplicates(subset=[C.SALE_ID])

    # Extra columns for grouping and analysis
    df[C.PROFIT] = df[C.NET] - df[C.COST]
    df[C.YEAR] = df[C.DATE].dt.year
    df[C.MONTH_NUM] = df[C.DATE].dt.month
    df[C.MONTH] = df[C.DATE].dt.strftime("%Y-%m")
    df[C.QUARTER] = df[C.DATE].dt.year.astype(str) + "-Q" + df[C.DATE].dt.quarter.astype(str)
    df[C.WEEKDAY] = df[C.DATE].dt.day_name()

    return df.sort_values(C.DATE).reset_index(drop=True)


def load_data(force_reload: bool = False) -> pd.DataFrame:
    """Return the clean sales DataFrame.

    First run: reads the Excel (slow, ~10-20 s) and saves a parquet copy.
    Later runs: reads the parquet copy (fast, <1 s).
    The parquet is rebuilt automatically if the Excel file is newer.
    """
    use_cache = (
        not force_reload
        and C.CLEAN_PATH.exists()
        and C.EXCEL_PATH.exists()
        and C.CLEAN_PATH.stat().st_mtime >= C.EXCEL_PATH.stat().st_mtime
    )
    if use_cache:
        return pd.read_parquet(C.CLEAN_PATH)

    if not C.EXCEL_PATH.exists():
        raise FileNotFoundError(
            f"Excel file not found: {C.EXCEL_PATH}\n"
            "Copy your sales file into the 'data' folder and name it 'sales_data.xlsx'."
        )

    raw = pd.read_excel(C.EXCEL_PATH, sheet_name=C.SHEET_NAME)
    df = _clean(raw)
    C.DATA_DIR.mkdir(exist_ok=True)
    df.to_parquet(C.CLEAN_PATH, index=False)
    return df


if __name__ == "__main__":
    data = load_data(force_reload=True)
    print(data.shape)
    print(data.head())

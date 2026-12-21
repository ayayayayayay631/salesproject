"""Run with:  pytest -q   (from the sales_project folder)"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core import config as C  # noqa: E402
from core import summaries as S  # noqa: E402
from core.data_loader import load_data  # noqa: E402
from core.filters import filter_sales  # noqa: E402


@pytest.fixture(scope="module")
def df():
    if not C.EXCEL_PATH.exists():
        pytest.skip("data/sales_data.xlsx not found")
    return load_data()


def test_no_filters_returns_everything(df):
    assert len(filter_sales(df)) == len(df)


def test_date_range_is_inclusive(df):
    d = filter_sales(df, "2025-03-01", "2025-03-31")
    assert d[C.DATE].min().strftime("%Y-%m-%d") >= "2025-03-01"
    assert d[C.DATE].max().strftime("%Y-%m-%d") <= "2025-03-31"
    assert (d[C.DATE].dt.month == 3).all()
    assert len(d) == (df[C.DATE].dt.month == 3).sum()


def test_single_day(df):
    d = filter_sales(df, "2025-06-15", "2025-06-15")
    assert (d[C.DATE].dt.strftime("%Y-%m-%d") == "2025-06-15").all()


def test_store_filter_string_and_list(df):
    a = filter_sales(df, stores="Gulberg Branch")
    b = filter_sales(df, stores=["Gulberg Branch"])
    assert len(a) == len(b) > 0
    assert (a[C.STORE] == "Gulberg Branch").all()


def test_combined_filters_match_manual_calculation(df):
    d = filter_sales(df, "2025-03-01", "2025-03-31",
                     stores="Gulberg Branch", products="Webcam HD")
    manual = df[(df[C.DATE].dt.month == 3) & (df[C.STORE] == "Gulberg Branch")
                & (df[C.PRODUCT] == "Webcam HD")]
    assert len(d) == len(manual)
    assert d[C.NET].sum() == pytest.approx(manual[C.NET].sum())


def test_empty_list_means_no_filter(df):
    assert len(filter_sales(df, stores=[])) == len(df)


def test_summary_totals_match_kpis(df):
    k = S.kpis(df)
    assert S.store_summary(df)["Net Sales"].sum() == pytest.approx(k["Net Sales"])
    assert S.product_summary(df)["Profit"].sum() == pytest.approx(k["Profit"])
    assert S.monthly_summary(df)["Transactions"].sum() == k["Transactions"]


def test_profit_definition(df):
    assert (df[C.PROFIT] - (df[C.NET] - df[C.COST])).abs().max() < 1e-6


def test_empty_result_does_not_crash(df):
    d = filter_sales(df, "2030-01-01", "2030-01-31")
    assert d.empty
    k = S.kpis(d)
    assert k["Transactions"] == 0 and k["Margin %"] == 0.0

"""One function that answers every 'give me data where ...' question."""
from __future__ import annotations

import pandas as pd

from core import config as C


def _as_list(value):
    """Accept None, a single value, or a list/tuple/set; return a list or None."""
    if value is None:
        return None
    if isinstance(value, (list, tuple, set)):
        return list(value) or None   # empty list = no filter
    return [value]


def filter_sales(
    df: pd.DataFrame,
    start_date=None,
    end_date=None,
    stores=None,
    products=None,
    categories=None,
    customers=None,
    payment_modes=None,
    min_amount: float | None = None,
    max_amount: float | None = None,
) -> pd.DataFrame:
    """Return only the rows matching ALL the given conditions.

    Every argument is optional. Leave it out (or None / empty list) to skip it.
    Dates are inclusive: start_date='2025-03-01', end_date='2025-03-31'
    includes both 1 March and 31 March.
    Amount limits apply to the 'Net Amount' column.
    """
    mask = pd.Series(True, index=df.index)

    if start_date is not None:
        mask &= df[C.DATE] >= pd.Timestamp(start_date).normalize()
    if end_date is not None:
        # include the whole end day
        mask &= df[C.DATE] < pd.Timestamp(end_date).normalize() + pd.Timedelta(days=1)

    for column, values in [
        (C.STORE, stores),
        (C.PRODUCT, products),
        (C.CATEGORY, categories),
        (C.CUSTOMER, customers),
        (C.PAYMENT, payment_modes),
    ]:
        values = _as_list(values)
        if values is not None:
            mask &= df[column].isin(values)

    if min_amount is not None:
        mask &= df[C.NET] >= min_amount
    if max_amount is not None:
        mask &= df[C.NET] <= max_amount

    return df[mask]


def available_options(df: pd.DataFrame) -> dict:
    """Lists used to fill dropdowns in the interface."""
    return {
        "stores": sorted(df[C.STORE].unique()),
        "products": sorted(df[C.PRODUCT].unique()),
        "categories": sorted(df[C.CATEGORY].unique()),
        "customers": sorted(df[C.CUSTOMER].unique()),
        "payment_modes": sorted(df[C.PAYMENT].unique()),
        "min_date": df[C.DATE].min().date(),
        "max_date": df[C.DATE].max().date(),
    }

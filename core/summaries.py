"""Totals and 'group by' reports (store-wise, product-wise, ...).

Definitions
-----------
Net Sales = sum of 'Net Amount' (after discount, including tax)
Profit    = Net Amount - Cost
Margin    = Profit / Net Sales   (a fraction: 0.38 means 38%)
"""
from __future__ import annotations

import pandas as pd

from core import config as C

SUM_COLS = [C.QTY, C.AMOUNT, C.DISCOUNT, C.TAX, C.NET, C.COST, C.PROFIT]


def kpis(df: pd.DataFrame) -> dict:
    """Headline numbers for whatever rows are passed in."""
    orders = len(df)
    net = float(df[C.NET].sum())
    profit = float(df[C.PROFIT].sum())
    gross = float(df[C.AMOUNT].sum())
    discount = float(df[C.DISCOUNT].sum())
    return {
        "Transactions": orders,
        "Quantity": int(df[C.QTY].sum()),
        "Gross Amount": gross,
        "Discount": discount,
        "Discount %": discount / gross if gross else 0.0,
        "Tax": float(df[C.TAX].sum()),
        "Net Sales": net,
        "Cost": float(df[C.COST].sum()),
        "Profit": profit,
        "Margin %": profit / net if net else 0.0,
        "Avg Sale Value": net / orders if orders else 0.0,
    }


def group_summary(df: pd.DataFrame, by, sort_by: str = C.NET,
                  ascending: bool = False) -> pd.DataFrame:
    """Summarise the data grouped by one column (or a list of columns)."""
    if df.empty:
        return pd.DataFrame()
    g = df.groupby(by, observed=True).agg(
        Transactions=(C.SALE_ID, "count"),
        Quantity=(C.QTY, "sum"),
        Amount=(C.AMOUNT, "sum"),
        Discount=(C.DISCOUNT, "sum"),
        Tax=(C.TAX, "sum"),
        **{"Net Sales": (C.NET, "sum")},
        Cost=(C.COST, "sum"),
        Profit=(C.PROFIT, "sum"),
    )
    g["Margin %"] = (g["Profit"] / g["Net Sales"]).fillna(0.0)
    g["Avg Sale Value"] = g["Net Sales"] / g["Transactions"]
    g["Share of Sales %"] = g["Net Sales"] / g["Net Sales"].sum()
    sort_col = "Net Sales" if sort_by == C.NET else sort_by
    g = g.sort_values(sort_col, ascending=ascending)
    return g.reset_index()


# ---- Ready-made wrappers ----
def store_summary(df):    return group_summary(df, C.STORE)
def product_summary(df):  return group_summary(df, [C.PRODUCT, C.CATEGORY])
def category_summary(df): return group_summary(df, C.CATEGORY)
def customer_summary(df): return group_summary(df, C.CUSTOMER)
def payment_summary(df):  return group_summary(df, C.PAYMENT)
def monthly_summary(df):  return group_summary(df, C.MONTH, sort_by=C.MONTH, ascending=True)
def daily_summary(df):    return group_summary(df, C.DATE, sort_by=C.DATE, ascending=True)


# ---- Detail for ONE store / ONE product ----
def store_detail(df: pd.DataFrame, store: str) -> dict:
    d = df[df[C.STORE] == store]
    return {
        "kpis": kpis(d),
        "products": product_summary(d),
        "categories": category_summary(d),
        "customers": customer_summary(d),
        "payments": payment_summary(d),
        "monthly": monthly_summary(d),
        "transactions": d.sort_values(C.DATE, ascending=False),
    }


def product_detail(df: pd.DataFrame, product: str) -> dict:
    d = df[df[C.PRODUCT] == product]
    return {
        "kpis": kpis(d),
        "stores": store_summary(d),
        "customers": customer_summary(d),
        "payments": payment_summary(d),
        "monthly": monthly_summary(d),
        "transactions": d.sort_values(C.DATE, ascending=False),
    }

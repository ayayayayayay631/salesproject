"""Deeper analysis: trends, rankings, patterns and plain-language insights."""
from __future__ import annotations

import pandas as pd

from core import config as C
from core import summaries as S


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Monthly Net Sales / Profit with month-over-month growth %."""
    m = S.monthly_summary(df)
    if m.empty:
        return m
    m["Sales Growth % (MoM)"] = m["Net Sales"].pct_change()
    m["Profit Growth % (MoM)"] = m["Profit"].pct_change()
    return m


def top_n(df: pd.DataFrame, by: str = C.PRODUCT, metric: str = "Net Sales",
          n: int = 5, ascending: bool = False) -> pd.DataFrame:
    """Top (or bottom, with ascending=True) N rows by a metric.

    `by` can be Product, Store, Category, Customer, Payment ...
    `metric` can be 'Net Sales', 'Profit', 'Quantity', 'Margin %', 'Transactions' ...
    """
    g = S.group_summary(df, by)
    if g.empty:
        return g
    return g.sort_values(metric, ascending=ascending).head(n).reset_index(drop=True)


def weekday_pattern(df: pd.DataFrame) -> pd.DataFrame:
    g = S.group_summary(df, C.WEEKDAY)
    if g.empty:
        return g
    g[C.WEEKDAY] = pd.Categorical(g[C.WEEKDAY], C.WEEKDAY_ORDER, ordered=True)
    return g.sort_values(C.WEEKDAY).reset_index(drop=True)


def discount_vs_margin(df: pd.DataFrame) -> pd.DataFrame:
    """How does the discount level change margin and volume?"""
    d = df.copy()
    d["disc_pct"] = (d[C.DISCOUNT] / d[C.AMOUNT]).fillna(0.0)
    bins = [-0.001, 0.0, 0.05, 0.10, 0.20, 1.0]
    labels = ["No discount", "0-5%", "5-10%", "10-20%", "20%+"]
    d["Discount Band"] = pd.cut(d["disc_pct"], bins=bins, labels=labels)
    g = S.group_summary(d, "Discount Band", sort_by="Discount Band", ascending=True)
    return g


def store_product_matrix(df: pd.DataFrame, value: str = C.NET) -> pd.DataFrame:
    """Rows = products, columns = stores."""
    return pd.pivot_table(df, index=C.PRODUCT, columns=C.STORE, values=value,
                          aggfunc="sum", fill_value=0)


def category_by_month(df: pd.DataFrame) -> pd.DataFrame:
    return pd.pivot_table(df, index=C.MONTH, columns=C.CATEGORY, values=C.NET,
                          aggfunc="sum", fill_value=0)


def insights(df: pd.DataFrame) -> list[str]:
    """Short plain-language findings for the current selection."""
    if df.empty:
        return ["No data for the selected filters."]
    out = []
    pct = lambda x: f"{x * 100:.1f}%"
    money = lambda x: f"Rs {x:,.0f}"

    stores = S.store_summary(df)
    best, worst = stores.iloc[0], stores.iloc[-1]
    out.append(f"Best store: **{best[C.STORE]}** with {money(best['Net Sales'])} "
               f"({pct(best['Share of Sales %'])} of sales).")
    if len(stores) > 1:
        out.append(f"Lowest store: **{worst[C.STORE]}** with {money(worst['Net Sales'])}.")

    prods = S.product_summary(df)
    out.append(f"Top product by sales: **{prods.iloc[0][C.PRODUCT]}** "
               f"({money(prods.iloc[0]['Net Sales'])}).")
    by_margin = prods.sort_values("Margin %", ascending=False)
    out.append(f"Highest-margin product: **{by_margin.iloc[0][C.PRODUCT]}** "
               f"({pct(by_margin.iloc[0]['Margin %'])}); "
               f"lowest: **{by_margin.iloc[-1][C.PRODUCT]}** "
               f"({pct(by_margin.iloc[-1]['Margin %'])}).")

    m = S.monthly_summary(df)
    if len(m) > 1:
        top_m, low_m = m.loc[m["Net Sales"].idxmax()], m.loc[m["Net Sales"].idxmin()]
        out.append(f"Strongest month: **{top_m[C.MONTH]}** ({money(top_m['Net Sales'])}); "
                   f"weakest: **{low_m[C.MONTH]}** ({money(low_m['Net Sales'])}).")

    w = weekday_pattern(df)
    if len(w) > 1:
        out.append(f"Busiest weekday by sales: **{w.loc[w['Net Sales'].idxmax(), C.WEEKDAY]}**.")

    cust = S.customer_summary(df)
    out.append(f"Biggest customer: **{cust.iloc[0][C.CUSTOMER]}** "
               f"({money(cust.iloc[0]['Net Sales'])}).")

    pay = S.payment_summary(df)
    out.append(f"Most used payment mode: **{pay.iloc[0][C.PAYMENT]}** "
               f"({pct(pay.iloc[0]['Share of Sales %'])} of sales).")
    return out


def trend(df: pd.DataFrame, freq: str = "MS", by: str | None = None) -> pd.DataFrame:
    """Sales over time. freq: 'D' daily, 'W' weekly, 'MS' monthly.

    Pass by=C.STORE (or any column) to get one line per store.
    """
    if df.empty:
        return pd.DataFrame()
    keys = [pd.Grouper(key=C.DATE, freq=freq)] + ([by] if by else [])
    g = df.groupby(keys, observed=True).agg(
        **{"Net Sales": (C.NET, "sum"), "Profit": (C.PROFIT, "sum"),
           "Quantity": (C.QTY, "sum"), "Transactions": (C.SALE_ID, "count")}
    ).reset_index()
    return g.rename(columns={C.DATE: "Period"})

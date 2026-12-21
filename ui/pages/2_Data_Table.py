"""Every sale in the chosen period, ready to search, sort and download."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st  # noqa: E402

from core import config as C  # noqa: E402
from ui import components as UI  # noqa: E402
from ui.sidebar import render_sidebar  # noqa: E402

df_all, df, info = render_sidebar("Data Table")

st.title("📋 Data Table")
UI.filter_banner(info, len(df))
st.caption("All sales for the filters on the left. Click a column title to sort. "
           "Use the download buttons to save exactly what you see.")

c1, c2 = st.columns([2, 3])
search = c1.text_input("🔍 Search", placeholder="Sale ID, customer or product name")
default_cols = [C.DATE, C.SALE_ID, C.STORE, C.CUSTOMER, C.PRODUCT, C.QTY, C.NET, C.PROFIT, C.PAYMENT]
cols = c2.multiselect("Columns to show", C.DETAIL_COLUMNS, default=default_cols)
if not cols:
    cols = default_cols

d = df
if search.strip():
    q = search.strip()
    hit = (d[C.SALE_ID].str.contains(q, case=False, regex=False)
           | d[C.CUSTOMER].str.contains(q, case=False, regex=False)
           | d[C.PRODUCT].str.contains(q, case=False, regex=False))
    d = d[hit]
    if d.empty:
        st.info("Nothing matches that search.")
        st.stop()

m1, m2, m3 = st.columns(3)
m1.metric("Rows", f"{len(d):,}")
m2.metric("Net Sales", UI.money_short(d[C.NET].sum()), help=UI.money(d[C.NET].sum()))
m3.metric("Profit", UI.money_short(d[C.PROFIT].sum()), help=UI.money(d[C.PROFIT].sum()))

table = d[cols].sort_values(C.DATE, ascending=False) if C.DATE in cols else d[cols]
UI.show_table(table, max_rows=5000, height=520, decimals=2)
UI.download_buttons(d[C.DETAIL_COLUMNS].sort_values(C.DATE, ascending=False), "sales_data")

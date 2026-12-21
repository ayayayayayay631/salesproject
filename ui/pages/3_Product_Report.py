"""Product summary for all products, then detail for one product."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st  # noqa: E402

from core import config as C  # noqa: E402
from core import summaries as S  # noqa: E402
from ui import components as UI  # noqa: E402
from ui.sidebar import render_sidebar  # noqa: E402

df_all, df, info = render_sidebar("Product Report")

st.title("📦 Product Report")
st.caption(" | ".join(info["chips"]))

# ------------------------------------------------------- all products
ps = S.product_summary(df)
st.subheader("Product summary")
metric = st.selectbox("Rank products by",
                      ["Net Sales", "Profit", "Quantity", "Transactions", "Margin %"])
ranked = ps.sort_values(metric, ascending=False)
UI.show(UI.bar(ranked, C.PRODUCT, metric, horizontal=True, height=480,
               tickfmt=".0%" if metric == "Margin %" else "~s"))
UI.show_table(ranked)
UI.download_buttons(ranked, "product_summary")

# --------------------------------------------------------- one product
st.divider()
st.subheader("Product detail")
product = st.selectbox("Choose a product", ps[C.PRODUCT].tolist())
d = S.product_detail(df, product)
tx = d["transactions"]

UI.kpi_cards(d["kpis"], [
    ["Net Sales", "Profit", "Margin %", "Transactions"],
    ["Quantity", "Avg Sale Value", "Discount", "Tax"],
])
r1, r2, r3, r4 = st.columns(4)
r1.metric("Category", tx[C.CATEGORY].iloc[0])
r2.metric("Product code", tx[C.PRODUCT_CODE].iloc[0])
r3.metric("Average rate", f"Rs {tx[C.RATE].mean():,.0f}")
r4.metric("Rate range", f"{tx[C.RATE].min():,.0f} – {tx[C.RATE].max():,.0f}")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["By store", "Monthly trend", "Customers", "Payment mode", "Transactions"])

with tab1:
    UI.show(UI.bar(d["stores"], C.STORE, "Net Sales", color=C.STORE,
                   color_map=UI.entity_colors(df_all, C.STORE), labels=True))
    UI.show_table(d["stores"])

with tab2:
    UI.show(UI.line(d["monthly"], C.MONTH, "Net Sales"))
    UI.show_table(d["monthly"])

with tab3:
    UI.show(UI.bar(d["customers"], C.CUSTOMER, "Net Sales", horizontal=True, height=480))
    UI.show_table(d["customers"])

with tab4:
    UI.show(UI.bar(d["payments"], C.PAYMENT, "Net Sales", color=C.PAYMENT,
                   color_map=UI.entity_colors(df_all, C.PAYMENT)))
    UI.show_table(d["payments"])

with tab5:
    cols = C.DETAIL_COLUMNS
    UI.show_table(tx[cols], max_rows=1000)
    UI.download_buttons(tx[cols], f"transactions_{product.replace(' ', '_')}")

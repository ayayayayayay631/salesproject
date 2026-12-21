"""Home page.  Run with:  streamlit run ui/app.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from core import config as C  # noqa: E402
from core import summaries as S  # noqa: E402
from ui import components as UI  # noqa: E402
from ui.sidebar import render_sidebar  # noqa: E402

df_all, df, info = render_sidebar("Sales Dashboard")

st.title("📊 Sales Dashboard")
print(info)
st.caption(" | ".join(info["chips"]))

UI.kpi_cards(S.kpis(df), [["Net Sales", "Profit", "Margin %", "Transactions"]])

st.divider()
st.subheader("Where do you want to go?")
c1, c2, c3, c4 = st.columns(4)
c1.page_link("pages/1_Overview.py", label="Overview", icon="📈")
c1.caption("Totals, trend, transactions list")
c2.page_link("pages/2_Store_Report.py", label="Store Report", icon="🏬")
c2.caption("Shop-wise comparison and detail")
c3.page_link("pages/3_Product_Report.py", label="Product Report", icon="📦")
c3.caption("Product summary and detail")
c4.page_link("pages/4_Analysis.py", label="Analysis", icon="🔬")
c4.caption("Trends, top/bottom, insights")

st.divider()
st.subheader("About the data")
a, b, c = st.columns(3)
a.metric("Total rows loaded", f"{len(df_all):,}")
b.metric("Data from", f"{df_all[C.DATE].min():%d %b %Y}")
c.metric("Data to", f"{df_all[C.DATE].max():%d %b %Y}")
st.markdown(
    "Use the **filters on the left** (date range, store, category, product, "
    "customer, payment mode). Every page updates to match.\n\n"
    "- **Net Sales** = Amount − Discount + Tax\n"
    "- **Profit** = Net Sales − Cost\n"
    "- **Margin %** = Profit ÷ Net Sales"
)

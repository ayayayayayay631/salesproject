"""Home page.  Run with:  streamlit run ui/Home.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from core import analysis as A  # noqa: E402
from core import config as C  # noqa: E402
from core import summaries as S  # noqa: E402
from ui import components as UI  # noqa: E402
from ui.sidebar import render_sidebar  # noqa: E402

df_all, df, info = render_sidebar("Sales Dashboard")

st.title("📊 Sales Dashboard")
UI.filter_banner(info, len(df))

UI.kpi_cards(S.kpis(df), [["Net Sales", "Profit", "Margin %", "Transactions"]])

freq = UI.auto_freq(info["start"], info["end"])
st.subheader(f"Sales trend ({UI.FREQ_LABELS[freq].lower()})")
UI.show(UI.line(A.trend(df, freq), "Period", "Net Sales", height=300))

st.subheader("What do you want to see?")
cards = [
    ("pages/1_Overview.py", "📈 Overview", "Totals and sales trend"),
    ("pages/2_Data_Table.py", "📋 Data Table", "Every sale. Search, sort, download"),
    ("pages/3_Shop_Wise.py", "🏬 Shop Wise", "Compare shops, or open one shop"),
    ("pages/4_Product_Wise.py", "📦 Product Wise", "Summary and detail of any product"),
    ("pages/5_Analysis.py", "🔬 Analysis", "Best/worst, growth, insights"),
]
for col, (path, label, hint) in zip(st.columns(len(cards)), cards):
    with col.container(border=True):
        st.page_link(path, label=label)
        st.caption(hint)

with st.expander("How are these numbers calculated?"):
    st.markdown(
        "- **Net Sales** = Amount − Discount + Tax\n"
        "- **Profit** = Net Sales − Cost\n"
        "- **Margin %** = Profit ÷ Net Sales\n\n"
        f"Data loaded: {len(df_all):,} sales from {df_all[C.DATE].min():%d %b %Y} "
        f"to {df_all[C.DATE].max():%d %b %Y}."
    )

"""Overview: totals, trend over time, and the transaction list."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st  # noqa: E402

from core import analysis as A  # noqa: E402
from core import config as C  # noqa: E402
from core import summaries as S  # noqa: E402
from ui import components as UI  # noqa: E402
from ui.sidebar import render_sidebar  # noqa: E402

df_all, df, info = render_sidebar("Overview")

st.title("📈 Overview")
UI.filter_banner(info, len(df))

UI.kpi_cards(S.kpis(df), [
    ["Net Sales", "Profit", "Margin %", "Transactions"],
    ["Quantity", "Avg Sale Value", "Discount", "Tax"],
])

# ---------------------------------------------------------------- trend
st.subheader("Trend over time")
c1, c2, c3 = st.columns(3)
FREQ = {"Daily": "D", "Weekly": "W", "Monthly": "MS"}
labels = list(FREQ)
freq_label = c1.radio("Group by", labels, horizontal=True,
                      index=list(FREQ.values()).index(UI.auto_freq(info["start"], info["end"])))
metric = c2.selectbox("Measure", ["Net Sales", "Profit", "Quantity", "Transactions"])
split = c3.checkbox("One line per store")

t = A.trend(df, FREQ[freq_label], C.STORE if split else None)
UI.show(UI.line(t, "Period", metric,
                color=C.STORE if split else None,
                color_map=UI.entity_colors(df_all, C.STORE)))

# ------------------------------------------------------------- breakdowns
left, right = st.columns(2)
with left:
    st.subheader("Sales by store")
    UI.show(UI.bar(S.store_summary(df), C.STORE, "Net Sales", labels=True))
with right:
    st.subheader("Sales by category")
    UI.show(UI.bar(S.category_summary(df), C.CATEGORY, "Net Sales", horizontal=True))

st.info("Need the individual sales? Open **Data Table** in the left menu.", icon="📋")

"""Deeper analysis: insights, trends, rankings, patterns."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st  # noqa: E402

from core import analysis as A  # noqa: E402
from core import config as C  # noqa: E402
from core import summaries as S  # noqa: E402
from ui import components as UI  # noqa: E402
from ui.sidebar import render_sidebar  # noqa: E402

df_all, df, info = render_sidebar("Analysis")

st.title("🔬 Analysis")
st.caption(" | ".join(info["chips"]))

# ------------------------------------------------------------- insights
st.subheader("Key findings")
for line in A.insights(df):
    st.markdown(f"- {line}")

# --------------------------------------------------------- monthly trend
st.divider()
st.subheader("Monthly trend and growth")
m = A.monthly_trend(df)
long = m.melt(id_vars=C.MONTH, value_vars=["Net Sales", "Profit"],
              var_name="Measure", value_name="Rs")
fig = UI.line(long, C.MONTH, "Rs", color="Measure",
              color_map={"Net Sales": UI.PALETTE[0], "Profit": UI.PALETTE[1]})
UI.show(fig)
if len(m) > 1:
    st.markdown("**Month-over-month sales growth**")
    UI.show(UI.bar(m.dropna(subset=["Sales Growth % (MoM)"]), C.MONTH,
                   "Sales Growth % (MoM)", tickfmt=".0%", height=280))
UI.show_table(m[[C.MONTH, "Net Sales", "Profit", "Margin %",
                 "Sales Growth % (MoM)", "Profit Growth % (MoM)"]])

# ---------------------------------------------------------- top / bottom
st.divider()
st.subheader("Top / bottom performers")
BY = {"Product": C.PRODUCT, "Store": C.STORE, "Category": C.CATEGORY,
      "Customer": C.CUSTOMER, "Payment mode": C.PAYMENT}
c1, c2, c3, c4 = st.columns(4)
by_label = c1.selectbox("Rank", list(BY))
metric = c2.selectbox("By", ["Net Sales", "Profit", "Quantity",
                             "Transactions", "Margin %", "Avg Sale Value"])
n = c3.slider("How many", 3, 15, 5)
order = c4.radio("Show", ["Top", "Bottom"], horizontal=True)
tn = A.top_n(df, BY[by_label], metric, n, ascending=(order == "Bottom"))
UI.show(UI.bar(tn, BY[by_label], metric, horizontal=True, height=max(240, 50 * len(tn)),
               tickfmt=".0%" if metric == "Margin %" else "~s"))
UI.show_table(tn)

# ----------------------------------------------------- weekday and payment
st.divider()
left, right = st.columns(2)
with left:
    st.subheader("Sales by weekday")
    UI.show(UI.bar(A.weekday_pattern(df), C.WEEKDAY, "Net Sales"))
with right:
    st.subheader("Payment mode split")
    UI.show(UI.bar(S.payment_summary(df), C.PAYMENT, "Net Sales", color=C.PAYMENT,
                   color_map=UI.entity_colors(df_all, C.PAYMENT)))

# ------------------------------------------------------ discount effect
st.divider()
st.subheader("Does discount hurt margin?")
dm = A.discount_vs_margin(df)
UI.show(UI.bar(dm, "Discount Band", "Margin %", tickfmt=".0%", height=300, labels=False))
UI.show_table(dm[["Discount Band", "Transactions", "Quantity", "Net Sales", "Profit", "Margin %"]])

# -------------------------------------------------- store x product matrix
st.divider()
st.subheader("Store × product sales")
UI.show(UI.heatmap(A.store_product_matrix(df)))

st.subheader("Category sales by month")
cm = A.category_by_month(df).reset_index().melt(
    id_vars=C.MONTH, var_name=C.CATEGORY, value_name="Net Sales")
UI.show(UI.bar(cm, C.MONTH, "Net Sales", color=C.CATEGORY,
               color_map=UI.entity_colors(df_all, C.CATEGORY), barmode="stack", height=420))

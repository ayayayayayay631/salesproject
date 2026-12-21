"""Shop-wise data: compare stores, then open one store in detail."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st  # noqa: E402

from core import config as C  # noqa: E402
from core import summaries as S  # noqa: E402
from ui import components as UI  # noqa: E402
from ui.sidebar import render_sidebar  # noqa: E402

df_all, df, info = render_sidebar("Store Report")

st.title("🏬 Store Report")
st.caption(" | ".join(info["chips"]))

# ------------------------------------------------------ all stores compared
ss = S.store_summary(df)
st.subheader("Store comparison")
UI.show_table(ss)

long = ss.melt(id_vars=C.STORE, value_vars=["Net Sales", "Profit"],
               var_name="Measure", value_name="Rs")
UI.show(UI.bar(long, C.STORE, "Rs", color="Measure",
               color_map={"Net Sales": UI.PALETTE[0], "Profit": UI.PALETTE[1]}))
UI.download_buttons(ss, "store_summary")

# ------------------------------------------------------------ one store
st.divider()
st.subheader("Store detail")
store = st.selectbox("Choose a store", ss[C.STORE].tolist())
d = S.store_detail(df, store)
colors = UI.entity_colors(df_all, C.STORE)
store_color = (colors or {}).get(store, UI.PALETTE[0])

UI.kpi_cards(d["kpis"], [
    ["Net Sales", "Profit", "Margin %", "Transactions"],
    ["Quantity", "Avg Sale Value", "Discount", "Tax"],
])

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Monthly trend", "Products", "Categories & payment", "Customers", "Transactions"])

with tab1:
    fig = UI.line(d["monthly"], C.MONTH, "Net Sales")
    fig.update_traces(line_color=store_color)
    UI.show(fig)
    UI.show_table(d["monthly"])

with tab2:
    UI.show(UI.bar(d["products"], C.PRODUCT, "Net Sales", horizontal=True, height=480))
    UI.show_table(d["products"])

with tab3:
    a, b = st.columns(2)
    with a:
        st.markdown("**By category**")
        UI.show(UI.bar(d["categories"], C.CATEGORY, "Net Sales", horizontal=True))
    with b:
        st.markdown("**By payment mode**")
        UI.show(UI.bar(d["payments"], C.PAYMENT, "Net Sales",
                       color=C.PAYMENT, color_map=UI.entity_colors(df_all, C.PAYMENT)))

with tab4:
    UI.show(UI.bar(d["customers"], C.CUSTOMER, "Net Sales", horizontal=True, height=480))
    UI.show_table(d["customers"])

with tab5:
    tx = d["transactions"][C.DETAIL_COLUMNS]
    UI.show_table(tx, max_rows=1000)
    UI.download_buttons(tx, f"transactions_{store.replace(' ', '_')}")

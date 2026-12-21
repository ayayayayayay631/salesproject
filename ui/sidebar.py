
"""Sidebar filters shared by every page."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd

from core import config as C
from core.data_loader import load_data
from core.filters import available_options, filter_sales


LIST_KEYS = [
    "f_stores",
    "f_categories",
    "f_products",
    "f_customers",
    "f_payments"
]


@st.cache_data(show_spinner="Loading data (first run takes a few seconds)...")
def get_data():
    return load_data()


def _reset_filters():
    """Reset all filters to their default values."""

    min_d, max_d, top = st.session_state["_bounds"]

    st.session_state["f_start_date"] = min_d
    st.session_state["f_end_date"] = max_d

    for key in LIST_KEYS:
        st.session_state[key] = []

    st.session_state["f_min"] = 0.0
    st.session_state["f_max"] = top


def render_sidebar(page_title: str = "Sales Dashboard"):
    """Draw shared filters and return all data, filtered data and info."""

    st.set_page_config(
        page_title=page_title,
        page_icon="📊",
        layout="wide"
    )

    try:
        df_all = get_data()

    except FileNotFoundError as err:
        st.error(str(err))
        st.stop()

    opts = available_options(df_all)

    min_d = opts["min_date"]
    max_d = opts["max_date"]

    top = float(df_all[C.NET].max())

    st.session_state["_bounds"] = (min_d, max_d, top)

    sb = st.sidebar

    sb.title("🔎 Filters")
    sb.caption(
        "Everything is shown unless you choose something. "
        "Filters apply to all pages."
    )

    # --------------------------------------------------
    # 1. DATE RANGE
    # --------------------------------------------------

    sb.markdown("##### 📅 1. Select Date Range")

    date_col1, date_col2 = sb.columns(2)

    with date_col1:
        start = sb.date_input(
            "From",
            value=min_d,
            min_value=min_d,
            max_value=max_d,
            key="f_start_date"
        )

    with date_col2:
        end = sb.date_input(
            "To",
            value=max_d,
            min_value=min_d,
            max_value=max_d,
            key="f_end_date"
        )

    if start > end:
        sb.error("Start date cannot be after end date.")
        st.stop()

    period_label = "Custom"

    # --------------------------------------------------
    # 2. STORE AND PRODUCT
    # --------------------------------------------------

    sb.markdown("##### 🏬 2. Store and Product")

    stores = sb.multiselect(
        "Store (shop)",
        opts["stores"],
        key="f_stores",
        placeholder="All stores"
    )

    categories = sb.multiselect(
        "Category",
        opts["categories"],
        key="f_categories",
        placeholder="All categories"
    )

    if categories:
        product_options = sorted(
            df_all.loc[
                df_all[C.CATEGORY].isin(categories),
                C.PRODUCT
            ].unique()
        )
    else:
        product_options = opts["products"]

    if "f_products" in st.session_state:
        st.session_state["f_products"] = [
            p for p in st.session_state["f_products"]
            if p in product_options
        ]

    products = sb.multiselect(
        "Product",
        product_options,
        key="f_products",
        placeholder="All products"
    )

    # --------------------------------------------------
    # 3. MORE FILTERS
    # --------------------------------------------------

    with sb.expander("➕ More filters (customer, payment, amount)"):

        customers = st.multiselect(
            "Customer",
            opts["customers"],
            key="f_customers",
            placeholder="All customers"
        )

        payments = st.multiselect(
            "Payment mode",
            opts["payment_modes"],
            key="f_payments",
            placeholder="All payment modes"
        )

        st.caption("Sale value (Net Amount per transaction)")

        min_amt = st.number_input(
            "Minimum",
            min_value=0.0,
            max_value=top,
            value=0.0,
            step=1000.0,
            key="f_min"
        )

        max_amt = st.number_input(
            "Maximum",
            min_value=0.0,
            max_value=top,
            value=top,
            step=1000.0,
            key="f_max"
        )

    # --------------------------------------------------
    # 4. RESET BUTTON
    # --------------------------------------------------

    sb.button(
        "↺ Reset all filters",
        on_click=_reset_filters,
        width="stretch"
    )

    # --------------------------------------------------
    # 5. APPLY FILTERS
    # --------------------------------------------------

    df = filter_sales(
        df_all,
        start_date=start,
        end_date=end,
        stores=stores,
        products=products,
        categories=categories,
        customers=customers,
        payment_modes=payments,
        min_amount=min_amt if min_amt > 0 else None,
        max_amount=max_amt if max_amt < top else None,
    )

    # --------------------------------------------------
    # 6. FILTER INFORMATION CHIPS
    # --------------------------------------------------

    chips = [
        f"📅 {start:%d %b %Y} → {end:%d %b %Y}"
    ]

    for icon, label, chosen in [
        ("🏬", "Store", stores),
        ("🗂", "Category", categories),
        ("📦", "Product", products),
        ("👤", "Customer", customers),
        ("💳", "Payment", payments)
    ]:

        if chosen:
            chips.append(
                f"{icon} {label}: {', '.join(chosen)}"
            )

    if min_amt > 0 or max_amt < top:
        chips.append(
            f"💰 Sale value {min_amt:,.0f} – {max_amt:,.0f}"
        )

    info = {
        "start": start,
        "end": end,
        "chips": chips
    }

    # --------------------------------------------------
    # 7. EMPTY DATA CHECK
    # --------------------------------------------------

    if df.empty:

        from ui.components import filter_banner

        filter_banner(info, 0)

        st.warning(
            "No sales match these filters. "
            "Try a bigger period or press "
            "**Reset all filters** in the sidebar."
        )

        st.stop()

    return df_all, df, info

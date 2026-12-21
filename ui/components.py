"""Reusable interface pieces: KPI cards, tables, charts, download buttons."""
from __future__ import annotations

import io

import pandas as pd
import plotly.express as px
import streamlit as st

from core import config as C

# Fixed colour order (one colour per entity, never re-assigned)
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600",
           "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK = "#666666"

PCT_COLS = {"Margin %", "Share of Sales %", "Discount %", C.MARGIN,
            "Sales Growth % (MoM)", "Profit Growth % (MoM)"}
MONEY_COLS = {"Amount", "Discount", "Tax", "Net Sales", "Cost", "Profit",
              "Avg Sale Value", "Gross Amount", C.RATE, C.AMOUNT, C.DISCOUNT,
              C.TAX, C.NET, C.COST, C.PROFIT}


# ---------------------------------------------------------------- numbers
def money(x: float) -> str:
    return f"Rs {x:,.0f}"


def money_short(x: float) -> str:
    sign = "-" if x < 0 else ""
    x = abs(x)
    for limit, suffix in [(1e9, "B"), (1e6, "M"), (1e3, "K")]:
        if x >= limit:
            return f"{sign}Rs {x / limit:,.2f}{suffix}"
    return f"{sign}Rs {x:,.0f}"


def _fmt_kpi(name: str, value) -> str:
    if name in ("Margin %", "Discount %"):
        return f"{value * 100:.1f}%"
    if name in ("Transactions", "Quantity"):
        return f"{int(value):,}"
    return money_short(value)


def auto_freq(start, end) -> str:
    """Pick a sensible trend grouping for the chosen period: D, W or MS."""
    days = (end - start).days + 1
    if days <= 92:
        return "D"
    if days <= 200:
        return "W"
    return "MS"


FREQ_LABELS = {"D": "Daily", "W": "Weekly", "MS": "Monthly"}


def kpi_cards(k: dict, rows: list[list[str]]) -> None:
    """Show KPI numbers. `rows` is a list of rows, each a list of KPI names."""
    for row in rows:
        cols = st.columns(len(row))
        for col, name in zip(cols, row):
            help_txt = None
            if name not in ("Margin %", "Discount %", "Transactions", "Quantity"):
                help_txt = money(k[name])
            col.metric(name, _fmt_kpi(name, k[name]), help=help_txt)


def filter_banner(info: dict, n_rows: int) -> None:
    """One line at the top of a page: how many sales and which filters are active."""
    chips = " ".join(f":blue-badge[{c}]" for c in info["chips"])
    st.markdown(f"**{n_rows:,} sales found** &nbsp; {chips}")


# ----------------------------------------------------------------- tables
def show_table(df: pd.DataFrame, max_rows: int | None = None, height=None,
               decimals: int = 0) -> None:
    d = df.copy()
    note = None
    if max_rows and len(d) > max_rows:
        note = f"Showing the first {max_rows:,} of {len(d):,} rows. Use the download buttons for all rows."
        d = d.head(max_rows)

    cfg = {}
    for c in d.columns:
        if c in PCT_COLS:
            d[c] = d[c] * 100
            cfg[c] = st.column_config.NumberColumn(c, format="%.1f%%")
        elif c in MONEY_COLS:
            d[c] = d[c].round(decimals)
            cfg[c] = st.column_config.NumberColumn(c, format="localized")
        elif c in ("Transactions", "Quantity", C.QTY):
            cfg[c] = st.column_config.NumberColumn(c, format="localized")
        elif c == C.DATE:
            cfg[c] = st.column_config.DateColumn(c, format="DD MMM YYYY")
    kwargs = {"height": height} if height else {}
    st.dataframe(d, column_config=cfg, hide_index=True, width="stretch", **kwargs)
    if note:
        st.caption(note)


@st.cache_data(show_spinner="Preparing Excel file...")
def _excel_bytes(df: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Report")
    return buf.getvalue()


def download_buttons(df: pd.DataFrame, name: str) -> None:
    """CSV (instant) and Excel (prepared when the box is ticked)."""
    c1, c2 = st.columns(2)
    c1.download_button("⬇ Download CSV", df.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"{name}.csv", mime="text/csv", key=f"csv_{name}")
    if c2.checkbox("Prepare Excel file", key=f"xl_{name}"):
        c2.download_button(
            "⬇ Download Excel", _excel_bytes(df), file_name=f"{name}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key=f"xlbtn_{name}")


# ----------------------------------------------------------------- charts
def entity_colors(df_all: pd.DataFrame, col: str) -> dict | None:
    """Stable colour per store / category / payment mode (same colour on every page)."""
    values = sorted(df_all[col].unique())
    if len(values) > len(PALETTE):
        return None
    return {v: PALETTE[i] for i, v in enumerate(values)}


def _style(fig, height: int, legend: bool, tickfmt: str | None, horizontal=False):
    fig.update_layout(
        template="plotly_white", height=height, font=dict(color=INK),
        margin=dict(l=10, r=10, t=20, b=10), showlegend=legend,
        legend=dict(orientation="h", y=1.08, x=0, title_text=""),
        plot_bgcolor="white", paper_bgcolor="white", bargap=0.35,
        hoverlabel=dict(bgcolor="white"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#d0d0d0", title_text=None)
    fig.update_yaxes(gridcolor="#efefef", zeroline=False, title_text=None)
    if tickfmt:
        (fig.update_xaxes if horizontal else fig.update_yaxes)(tickformat=tickfmt)
    return fig


def bar(df, cat, val, color=None, color_map=None, horizontal=False,
        barmode="group", tickfmt="~s", height=360, labels=False):
    kw = dict(barmode=barmode)
    if color:
        kw.update(color=color, color_discrete_map=color_map,
                  color_discrete_sequence=PALETTE)
    else:
        kw.update(color_discrete_sequence=[PALETTE[0]])
    if horizontal:
        fig = px.bar(df, x=val, y=cat, orientation="h", **kw)
        fig.update_yaxes(categoryorder="total ascending")
    else:
        fig = px.bar(df, x=cat, y=val, **kw)
    fig.update_traces(marker_cornerradius=4)
    if labels:
        fig.update_traces(texttemplate="%{value:~s}", textposition="outside",
                          cliponaxis=False)
    legend = bool(color) and df[color].nunique() > 1
    return _style(fig, height, legend, tickfmt, horizontal)


def line(df, x, y, color=None, color_map=None, tickfmt="~s", height=360):
    kw = {}
    if color:
        kw.update(color=color, color_discrete_map=color_map,
                  color_discrete_sequence=PALETTE)
    else:
        kw.update(color_discrete_sequence=[PALETTE[0]])
    fig = px.line(df, x=x, y=y, markers=df[x].nunique() <= 24, **kw)
    fig.update_traces(line_width=2, marker_size=7)
    legend = bool(color) and df[color].nunique() > 1
    return _style(fig, height, legend, tickfmt)


def heatmap(matrix: pd.DataFrame, height=480):
    fig = px.imshow(matrix, aspect="auto", text_auto=".2s",
                    color_continuous_scale=[[0, "#cce3fd"], [1, "#0e3d7e"]])
    fig.update_layout(template="plotly_white", height=height,
                      margin=dict(l=10, r=10, t=20, b=10), font=dict(color=INK),
                      coloraxis_showscale=False)
    fig.update_xaxes(title_text=None, side="top")
    fig.update_yaxes(title_text=None)
    return fig


def show(fig) -> None:
    st.plotly_chart(fig, width="stretch", theme=None)

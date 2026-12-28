import sqlite3

import plotly.express as px
import streamlit as st

import data_loader as dl

st.set_page_config(page_title="Sales Dashboard", layout="wide")
st.title("Sales Dashboard")

# ---------- Data source ----------
st.sidebar.header("Data source")
source = st.sidebar.radio("Choose", ["Sample data", "CSV / Excel", "Database (SQLite)"])

try:
    if source == "Sample data":
        raw = dl.load_file("sample_data/sales.csv", "sales.csv")
    elif source == "CSV / Excel":
        file = st.sidebar.file_uploader("Upload file", type=["csv", "xlsx"])
        if file is None:
            st.info("Upload a CSV or Excel file to begin.")
            st.stop()
        raw = dl.load_file(file, file.name)
    else:
        file = st.sidebar.file_uploader("Upload database", type=["db", "sqlite"])
        if file is None:
            st.info("Upload a SQLite database to begin.")
            st.stop()
        table = st.sidebar.selectbox("Table", dl.list_tables(file.getvalue()))
        raw = dl.load_table(file.getvalue(), table)
    df = dl.clean(raw)
except (ValueError, sqlite3.Error, OSError) as e:
    st.error(f"Could not load the data. {e}")
    st.stop()

# ---------- Filters and slicers ----------
st.sidebar.header("Filters")
first, last = df["date"].min().date(), df["date"].max().date()
dates = st.sidebar.date_input("Date range", (first, last), min_value=first, max_value=last)
start, end = dates if len(dates) == 2 else (first, last)
data = df[df["date"].dt.date.between(start, end)]
for col in ("region", "category", "product"):
    options = sorted(df[col].astype(str).unique())
    picked = st.sidebar.multiselect(col.title(), options, placeholder="All")
    if picked:
        data = data[data[col].astype(str).isin(picked)]

if data.empty:
    st.warning("No sales match these filters. Widen your selection.")
    st.stop()

# ---------- KPIs ----------
total = data["sales"].sum()
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total sales", f"₹{total:,.0f}")
k2.metric("Orders", f"{len(data):,}")
k3.metric("Units sold", f"{data['quantity'].sum():,.0f}")
k4.metric("Average order value", f"₹{total / len(data):,.0f}")

# ---------- Charts ----------
monthly = data.groupby(data["date"].dt.to_period("M"))["sales"].sum()
monthly.index = monthly.index.to_timestamp()
st.plotly_chart(px.line(monthly.reset_index(), x="date", y="sales",
                        markers=True, title="Monthly revenue trend"))

left, right = st.columns(2)
top_n = left.slider("Top products to show", 3, 10, 5)
top = data.groupby("product")["sales"].sum().nlargest(top_n).sort_values()
left.plotly_chart(px.bar(top.reset_index(), x="sales", y="product",
                         orientation="h", title="Top products"))
right.plotly_chart(px.pie(data, names="region", values="sales",
                          hole=0.5, title="Sales by region"))
st.plotly_chart(px.bar(data.groupby("category", as_index=False)["sales"].sum(),
                       x="category", y="sales", title="Sales by category"))

# ---------- Table and export ----------
with st.expander("View filtered data"):
    st.dataframe(data, hide_index=True)
    st.download_button("Download as CSV", data.to_csv(index=False),
                       "filtered_sales.csv", "text/csv")

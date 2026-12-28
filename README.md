# Sales Dashboard

Interactive sales dashboard built with Python, Streamlit, pandas and Plotly.

## Features
- Import from CSV, Excel or a SQLite database
- KPIs: total sales, orders, units sold, average order value
- Revenue trend, top products, sales by region and category
- Filters for date, region, category and product
- Export filtered data

## Run
    pip install -r requirements.txt
    streamlit run app.py

## Data format
Columns: `date, region, category, product, quantity, unit_price`.
Each row counts as one order. Sample files are in `sample_data/`
(regenerate with `python make_sample_data.py`).

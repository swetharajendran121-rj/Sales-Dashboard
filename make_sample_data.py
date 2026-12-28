"""Create sample sales data as CSV, Excel and SQLite."""
import sqlite3

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
products = {"Laptop": ("Electronics", 55000), "Phone": ("Electronics", 18000),
            "Headphones": ("Accessories", 2500), "Keyboard": ("Accessories", 1200),
            "Chair": ("Furniture", 6500), "Desk": ("Furniture", 9000)}
n = 1000
names = rng.choice(list(products), n)
df = pd.DataFrame({
    "date": rng.choice(pd.date_range("2025-01-01", "2025-12-31"), n),
    "region": rng.choice(["North", "South", "East", "West"], n),
    "category": [products[p][0] for p in names],
    "product": names,
    "quantity": rng.integers(1, 6, n),
    "unit_price": [products[p][1] for p in names],
}).sort_values("date")

df.to_csv("sample_data/sales.csv", index=False)
df.to_excel("sample_data/sales.xlsx", index=False)
conn = sqlite3.connect("sample_data/sales.db")
df.to_sql("sales", conn, index=False, if_exists="replace")
conn.close()

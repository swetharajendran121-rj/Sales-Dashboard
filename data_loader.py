"""Load sales data from CSV, Excel or SQLite, then validate and clean it."""
import os
import sqlite3
import tempfile
from contextlib import closing

import pandas as pd

REQUIRED = ["date", "region", "category", "product", "quantity", "unit_price"]


def load_file(file, name):
    """Read a CSV or Excel file (path or uploaded file object)."""
    if name.lower().endswith(".csv"):
        return pd.read_csv(file)
    return pd.read_excel(file)


def list_tables(db_bytes):
    return _query(db_bytes, "SELECT name FROM sqlite_master WHERE type='table'")["name"].tolist()


def load_table(db_bytes, table):
    safe = table.replace('"', '""')
    return _query(db_bytes, f'SELECT * FROM "{safe}"')


def _query(db_bytes, sql):
    # sqlite3 needs a real file, so write the upload to a temporary one
    with tempfile.NamedTemporaryFile(delete=False, suffix=".db") as tmp:
        tmp.write(db_bytes)
    try:
        with closing(sqlite3.connect(tmp.name)) as conn:
            return pd.read_sql(sql, conn)
    finally:
        os.remove(tmp.name)


def clean(df):
    """Standardise column names and types; drop unusable rows."""
    df = df.rename(columns=lambda c: str(c).strip().lower().replace(" ", "_"))
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in ("quantity", "unit_price"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=REQUIRED)
    if df.empty:
        raise ValueError("No valid rows. Check the date and number columns.")
    df["sales"] = df["quantity"] * df["unit_price"]
    return df

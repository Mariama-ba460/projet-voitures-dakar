"""Base SQLite : une table par source."""
import sqlite3

import pandas as pd

DB = "data/cars.db"


def load(table):
    with sqlite3.connect(DB) as conn:
        exists = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,)
        ).fetchone()
        return pd.read_sql_query(f"SELECT * FROM {table}", conn) if exists else pd.DataFrame()


def save(table, df):
    """Ajoute les nouvelles lignes sans doublons. Retourne le total."""
    if df.empty:
        return len(load(table))
    full = pd.concat([load(table), df], ignore_index=True).drop_duplicates()
    with sqlite3.connect(DB) as conn:
        full.to_sql(table, conn, if_exists="replace", index=False)
    return len(full)

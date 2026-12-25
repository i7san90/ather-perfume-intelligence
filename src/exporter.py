from pathlib import Path
import sqlite3
import pandas as pd

DB = Path("data/perfumes.sqlite3")

def export_all():
    if not DB.exists():
        raise FileNotFoundError("Database does not exist yet. Run collection first.")
    conn = sqlite3.connect(DB)
    try:
        df = pd.read_sql_query("SELECT * FROM perfumes ORDER BY id", conn)
    finally:
        conn.close()
    Path("data").mkdir(exist_ok=True)
    df.to_csv("data/perfumes.csv", index=False, encoding="utf-8-sig")
    df.to_excel("data/perfumes.xlsx", index=False)
    return len(df)

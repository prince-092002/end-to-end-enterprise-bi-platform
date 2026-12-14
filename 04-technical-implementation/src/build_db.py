"""Load data/raw CSVs verbatim as text into SQLite (data/bi.db, raw_* tables with src_row) and run sql/01..03.
Callers: run_all.py, tests. Python only loads the files; all cleaning is in the SQL."""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TABLES = ["sales_order_lines", "products", "customers", "gl_expenses", "budget", "inventory_month_end", "user_access",
          "accounts", "cost_centers"]


def build(db=ROOT / "data" / "bi.db", raw=ROOT / "data" / "raw"):
    Path(db).unlink(missing_ok=True)
    con = sqlite3.connect(db)
    for t in TABLES:
        df = pd.read_csv(Path(raw) / f"{t}.csv", dtype=str, keep_default_na=False)
        df.insert(0, "src_row", range(1, len(df) + 1))  # source row ID used by rejected_rows
        df.to_sql(f"raw_{t}", con, index=False)
    for f in sorted((ROOT / "sql").glob("0*.sql")):
        con.executescript(f.read_text(encoding="utf-8"))
    con.commit()
    return con


if __name__ == "__main__":
    c = build()
    print(pd.read_sql("SELECT * FROM v_base", c).T.to_string())

"""Each planted defect type is handled; a tiny hand-made sales file proves the rules, the real data proves the counts."""
import shutil
import sqlite3
import sys

import pandas as pd

import build_db
from generate import PLANTED

COLS = ["order_id", "line_no", "order_date", "sku", "quantity", "unit_price", "discount_rate", "channel", "warehouse", "customer_id"]
GOOD = ["SO1", 1, "2024-01-05", "QF-K01", 2, 10.0, 0.1, "Online", "East", "C0001"]


def test_each_defect_type_on_a_tiny_file(tmp_path):
    raw = tmp_path / "raw"
    shutil.copytree(build_db.ROOT / "data" / "raw", raw)
    rows = [GOOD,
            GOOD,                                                          # row 2: exact duplicate -> rejected 'duplicate'
            ["SO2", 1, "2024-01-06", " qf-k02 ", 3, 10.0, 0, "Online", "East", "C0001"],   # SKU case and spaces -> kept, cleaned
            ["SO3", 1, "2024-01-07", "QF-K01", 1, 10.0, 0, "", "East", "C0001"],          # empty channel -> rejected
            ["SO4", 1, "2024-01-08", "QF-ZZZ", 1, 10.0, 0, "Online", "East", "C0001"],    # orphan SKU -> rejected
            ["SO1", 101, "2024-01-20", "QF-K01", -1, 10.0, 0.1, "Online", "East", "C0001"]]  # return: valid
    pd.DataFrame(rows, columns=COLS).to_csv(raw / "sales_order_lines.csv", index=False)
    con = build_db.build(tmp_path / "t.db", raw)
    rej = dict(con.execute("SELECT source_row_id, reason FROM rejected_rows").fetchall())
    assert rej == {2: "duplicate", 4: "empty channel", 5: "unknown SKU"}
    assert con.execute("SELECT COUNT(*) FROM fact_sales").fetchone()[0] == 3
    assert con.execute("SELECT COUNT(*) FROM fact_sales f JOIN dim_product p USING (product_key) WHERE p.sku = 'QF-K02'").fetchone()[0] == 1
    assert con.execute("SELECT quantity, is_return, net_revenue FROM fact_sales WHERE line_no = 101").fetchone() == (-1, 1, -9.0)


def test_planted_counts_on_real_data(T):
    rej = T["rejected_rows"].reason.value_counts().to_dict()
    assert rej == {k: PLANTED[k] for k in ("duplicate", "empty channel", "unknown SKU")}
    raw = pd.read_csv(build_db.ROOT / "data" / "raw" / "sales_order_lines.csv", dtype=str, keep_default_na=False)
    assert len(T["fact_sales"]) + len(T["rejected_rows"]) == len(raw)
    assert (T["fact_sales"].is_return == 1).sum() == (raw.quantity.astype(int) < 0).sum() > 0  # returns kept, none rejected
    assert T["dim_product"].sku.eq(T["dim_product"].sku.str.strip().str.upper()).all() and len(T["dim_product"]) == 60

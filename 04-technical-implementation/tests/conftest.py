import sqlite3
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import build_db, generate  # noqa: E402

STAR = ["fact_sales", "fact_expense", "fact_budget", "fact_inventory", "dim_date", "dim_product", "dim_channel", "dim_warehouse",
        "dim_account", "dim_cost_center", "dim_customer", "security_user_access", "rejected_rows"]


@pytest.fixture(scope="session")
def T():
    """Star tables built from the published seed (rebuilt here, so the tests do not depend on run_all.py having run)."""
    generate.main()
    con = build_db.build()
    return {t: pd.read_sql(f"SELECT * FROM {t}", con) for t in STAR}

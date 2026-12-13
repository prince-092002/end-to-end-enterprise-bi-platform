"""One command: generate (seed 1) -> build SQLite star schema -> export CSVs and expected values -> verify export -> check.py.
Prints the headline KPIs, a hash of every CSV (same seed, same hash) and the runtime. Usage: python run_all.py"""
import contextlib
import hashlib
import io
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import build_db, generate  # noqa: E402

t0 = time.time()
with contextlib.redirect_stdout(io.StringIO()):
    generate.main()  # asserts the planted defect counts
con = build_db.build()
for script in ["powerbi/export_tables.py", "powerbi/verify_export.py", "check.py"]:
    r = subprocess.run([sys.executable, str(ROOT / script)], capture_output=True, text=True, cwd=ROOT)
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip()[-300:]
    print(f"{script}: {'ok' if r.returncode == 0 else 'FAILED'}  {last}")
    if r.returncode:
        sys.exit(r.stdout[-2000:] + r.stderr[-2000:])

v = lambda kpi, p: con.execute(f"SELECT value FROM v_kpi_{kpi} WHERE period = ?", (p,)).fetchone()[0]
print("\nHeadline KPIs (SQL views)")
print(f"  Net revenue 2024 {v('net_revenue', '2024'):,.0f} | 2025 {v('net_revenue', '2025'):,.0f} | YoY 2025 {v('revenue_yoy', '2025'):.1%}")
print(f"  Gross margin {v('gross_margin', 'All'):.1%} | operating margin {v('operating_margin', 'All'):.1%} | expense variance {v('expense_variance', 'All'):+.1%}")
print(f"  Inventory turns {v('inventory_turns', 'All'):.2f} | days on hand {v('days_on_hand', 'All'):.1f} | return rate {v('return_rate', 'All'):.1%}")
print("  Rejected rows:", dict(con.execute("SELECT reason, COUNT(*) FROM rejected_rows GROUP BY reason").fetchall()))
h = hashlib.sha256()
for f in sorted(list((ROOT / "data" / "raw").glob("*.csv")) + list((ROOT / "powerbi" / "data").glob("*.csv")) + [ROOT / "powerbi" / "expected_values.md"]):
    h.update(f.name.encode() + f.read_bytes())
print(f"\nCSV + expected_values hash {h.hexdigest()[:16]}  runtime {time.time() - t0:.0f} s")

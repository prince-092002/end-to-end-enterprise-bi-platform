"""The single self-check. Cleans data/raw again in pandas (does not read staging tables or the SQL), then asserts that the
star schema in data/bi.db, the SQL KPI views and the RLS rules reproduce the headline numbers. Prints a PASS table.
Usage: python check.py"""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from generate import PLANTED  # noqa: E402
from kpi import kpis, rls_scope  # noqa: E402

raw = lambda n: pd.read_csv(ROOT / "data" / "raw" / f"{n}.csv", dtype=str, keep_default_na=False)
con = sqlite3.connect(f"file:{ROOT / 'data' / 'bi.db'}?mode=ro", uri=True)
db = lambda q: con.execute(q).fetchone()[0]
rows = []


def ok(name, a, b, tol=1e-6):
    assert (pd.isna(a) and pd.isna(b)) or abs(a - b) <= tol + 1e-9 * abs(b), f"{name}: independent {a} vs database {b}"
    rows.append((name, f"{a:,.4f}" if not pd.isna(a) else "blank", f"{b:,.4f}" if not pd.isna(b) else "blank"))


# ---- independent cleaning of the raw files ----
prod = raw("products").assign(sku=lambda d: d.sku.str.strip().str.upper(), unit_cost=lambda d: d.unit_cost.astype(float))
assert prod.sku.is_unique and len(prod) == 60
cost = prod.set_index("sku").unit_cost
s = raw("sales_order_lines")
s = s.assign(sku=s.sku.str.strip().str.upper(), channel=s.channel.str.strip(), warehouse=s.warehouse.str.strip(),
             quantity=s.quantity.astype(int), unit_price=s.unit_price.astype(float), discount_rate=s.discount_rate.astype(float))
dup = s.duplicated()
empty = ~dup & (s.channel == "")
orphan = ~dup & ~empty & ~s.sku.isin(cost.index)
reasons = {"duplicate": dup.sum(), "empty channel": empty.sum(), "unknown SKU": orphan.sum()}
assert reasons == {k: PLANTED[k] for k in reasons}, f"rejected counts {reasons} differ from the planted counts {PLANTED}"
k = s[~(dup | empty | orphan)].copy()
k["net_revenue"] = (k.quantity * k.unit_price * (1 - k.discount_rate)).round(4)
k["cogs"] = (k.quantity * k.sku.map(cost)).round(4)
k["date_key"] = k.order_date.str.replace("-", "").astype(int)
assert (k.quantity < 0).sum() == (s.quantity < 0).sum(), "returns must all be kept"
assert not k.duplicated(["order_id", "line_no"]).any()

# ---- kept + rejected = raw, per table ----
rej = pd.read_sql("SELECT * FROM rejected_rows", con)
ok("sales: kept + rejected = raw", len(k) + len(rej), len(s))
ok("sales: rows in fact_sales", len(k), db("SELECT COUNT(*) FROM fact_sales"))
for r, n in reasons.items():
    ok(f"rejected '{r}'", n, (rej.reason == r).sum())
assert set(rej.source_table) == {"sales_order_lines"} and rej.source_row_id.is_unique
ok("rejected row IDs = raw row numbers", float(sorted((s.index[dup | empty | orphan] + 1).tolist()) == sorted(rej.source_row_id.tolist())), 1.0)
for t, f in [("gl_expenses", "fact_expense"), ("budget", "fact_budget"), ("inventory_month_end", "fact_inventory")]:
    ok(f"{t}: rows = raw", db(f"SELECT COUNT(*) FROM {f}") + 0, len(raw(t)))

# ---- totals: raw cleaned vs star ----
gl, bu, iv = raw("gl_expenses"), raw("budget"), raw("inventory_month_end")
iv = iv.assign(sku=iv.sku.str.strip().str.upper(), units=iv.units_on_hand.astype(int))
iv["value"] = (iv.units * iv.sku.map(cost)).round(4)
ok("net revenue", k.net_revenue.sum(), db("SELECT SUM(net_revenue) FROM fact_sales"))
ok("COGS", k.cogs.sum(), db("SELECT SUM(cogs) FROM fact_sales"))
ok("operating expense", gl.amount.astype(float).sum(), db("SELECT SUM(amount) FROM fact_expense"))
ok("budget expense", bu.budget_amount.astype(float).sum(), db("SELECT SUM(budget_amount) FROM fact_budget"))
ok("inventory value (all month-ends)", iv.value.sum(), db("SELECT SUM(inventory_value) FROM fact_inventory"))

# ---- each KPI: hand calculation from the raw pass vs the SQL view, three periods ----
D = pd.DataFrame({"date": pd.date_range("2024-01-01", "2025-12-31")})
D["date_key"], D["year"], D["year_month"] = D.date.dt.strftime("%Y%m%d").astype(int), D.date.dt.year, D.date.dt.strftime("%Y-%m")
E = pd.DataFrame({"date_key": gl.posting_date.str.replace("-", "").astype(int), "amount": gl.amount.astype(float)})
B = pd.DataFrame({"date_key": bu.month.str.replace("-", "").astype(int), "budget_amount": bu.budget_amount.astype(float)})
I = pd.DataFrame({"date_key": iv.month_end_date.str.replace("-", "").astype(int), "inventory_value": iv.value})
VIEWS = {"Net Revenue": "net_revenue", "Gross Units Sold": "gross_units_sold", "Average Order Value": "average_order_value",
         "Return Rate %": "return_rate", "Gross Margin %": "gross_margin", "Revenue YoY %": "revenue_yoy", "Operating Expense": "operating_expense",
         "Expense Variance %": "expense_variance", "Operating Margin %": "operating_margin", "Inventory Value": "inventory_value",
         "Inventory Turns (annualised)": "inventory_turns", "Days of Inventory on Hand": "days_on_hand"}
for label, year, ym in [("All", None, None), ("2024", 2024, None), ("2025", 2025, None), ("2025-01", 2025, "2025-01")]:
    h = kpis(k, E, B, I, D, year, ym)
    for m, v in VIEWS.items():
        got = con.execute(f"SELECT value FROM v_kpi_{v} WHERE period = ?", (label,)).fetchone()[0]
        ok(f"KPI {m} [{label}]", h[m], float("nan") if got is None else got)

# Jan 2025 (Year 2025 + Month Jan): blocks above include it; here the prior year, filter counts and a non-blank YoY are pinned
j = kpis(k, E, B, I, D, 2025, "2025-01")
assert (j["Months in Filter"], j["Days in Filter"]) == (1, 31) and not pd.isna(j["Revenue YoY %"])
ok("Jan 2025 Net Revenue Prior Year (Jan 2024)", j["Net Revenue Prior Year"], db("SELECT net_revenue_py FROM v_base WHERE period = '2025-01'"))
ok("Jan 2025 Average Inventory (one month-end)", j["Average Inventory"], db("SELECT avg_inventory FROM v_base WHERE period = '2025-01'"))
ok("Jan 2025 Inventory Value = Jan month-end", j["Inventory Value"], iv[iv.month_end_date == "2025-01-31"].value.sum())

# ---- RLS completeness (kpi dictionary rule 17), from the star schema ----
T = {t: pd.read_sql(f"SELECT * FROM {t}", con) for t in ["fact_sales", "fact_expense", "fact_budget", "fact_inventory", "dim_cost_center",
                                                         "dim_channel", "dim_warehouse", "security_user_access", "rejected_rows"]}
ua = T["security_user_access"]
scopes = {u: rls_scope(T, r, u) for u, r in zip(ua.user_upn, ua.role)}
ch_users, wh_users = ua[ua.role == "Channel"].user_upn, ua[ua.role == "Warehouse"].user_upn
ok("channel revenue summed = total", sum(scopes[u][0].net_revenue.sum() for u in ch_users), T["fact_sales"].net_revenue.sum())
ok("warehouse revenue summed = total", sum(scopes[u][0].net_revenue.sum() for u in wh_users), T["fact_sales"].net_revenue.sum())
ok("warehouse inventory summed = total", sum(scopes[u][3].inventory_value.sum() for u in wh_users), T["fact_inventory"].inventory_value.sum())
corp = T["dim_cost_center"].query("cost_center_type == 'Corporate'").cost_center_key
ok("channel + warehouse + Corporate expense = total",
   sum(scopes[u][1].amount.sum() for u in list(ch_users) + list(wh_users)) + T["fact_expense"][T["fact_expense"].cost_center_key.isin(corp)].amount.sum(),
   T["fact_expense"].amount.sum())
ok("channel + warehouse + Corporate budget = total",
   sum(scopes[u][2].budget_amount.sum() for u in list(ch_users) + list(wh_users)) + T["fact_budget"][T["fact_budget"].cost_center_key.isin(corp)].budget_amount.sum(),
   T["fact_budget"].budget_amount.sum())
# ---- tie the scopes back to raw by NAME, so a swapped key mapping fails ----
ru = raw("user_access").set_index("user_upn")
gl_cc = gl.assign(amount=gl.amount.astype(float)).groupby("cost_center").amount.sum()
raw_rev = {"channel": k.groupby("channel").net_revenue.sum(), "warehouse": k.groupby("warehouse").net_revenue.sum()}
raw_inv = iv.groupby("warehouse").value.sum()
cc_name = T["dim_cost_center"].set_index("cost_center_key").cost_center_name
for u in ua.user_upn:
    r = ru.loc[u]
    if r.role == "Full":
        continue
    S_, E_, _, I_, _ = scopes[u]
    mine = r.channel if r.role == "Channel" else r.warehouse
    ok(f"{u.split('@')[0]}: revenue = raw {mine}", raw_rev[r.role.lower()][mine], S_.net_revenue.sum())
    ok(f"{u.split('@')[0]}: expense = raw cost centre {mine}", gl_cc[mine], E_.amount.sum())
    ok(f"{u.split('@')[0]}: inventory = raw", raw_inv[mine] if r.role == "Warehouse" else raw_inv.sum(), I_.inventory_value.sum())
    assert set(E_.cost_center_key.map(cc_name)) == {mine}
for role in ("Channel", "Warehouse"):
    s_, e_, b_, i_, n_ = rls_scope(T, role, "unmapped.user@quillfern.example")
    ok(f"unmapped user sees nothing ({role} role)", len(s_) + len(e_) + len(b_) + len(i_) + n_, 0)

print(f"{'check':<52}{'independent pandas':>22}{'database':>22}   result")
for n, a, b in rows:
    print(f"{n:<52}{a:>22}{b:>22}   PASS")
print(f"\nALL {len(rows)} CHECKS PASS")

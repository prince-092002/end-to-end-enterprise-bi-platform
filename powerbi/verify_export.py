"""Check powerbi/data/*.csv against data/bi.db and recompute every measure in pandas (src/kpi.py) from the CSVs.
DAX and M are not executed here. This proves the exported data, the measure logic against the SQL KPI views, and that every
column named in power_query.m, measures.dax and rls_roles.dax exists. Run after export_tables.py. Exit 1 on any failure."""
import json
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

P = Path(__file__).resolve().parent
ROOT = P.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(P))
from export_tables import TABLES, expected_values  # noqa: E402
from kpi import display, insight_sales, kpis  # noqa: E402

con = sqlite3.connect(f"file:{ROOT / 'data' / 'bi.db'}?mode=ro", uri=True)
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        fails.append(name)


def close(a, b):
    if pd.isna(a) or pd.isna(b):
        return pd.isna(a) and pd.isna(b)
    return abs(a - b) <= 1e-6 + 1e-9 * abs(b)


T = {t: pd.read_csv(P / "data" / f"{t}.csv") for t in TABLES}
for t in TABLES:
    n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    check(f"row count {t}", len(T[t]) == n, f"csv {len(T[t])} db {n}")
S, E, B, I, D = T["fact_sales"], T["fact_expense"], T["fact_budget"], T["fact_inventory"], T["dim_date"]
for t, k in [("dim_date", ["date_key"]), ("dim_product", ["product_key"]), ("dim_channel", ["channel_key"]), ("dim_warehouse", ["warehouse_key"]),
             ("dim_account", ["account_key"]), ("dim_cost_center", ["cost_center_key"]), ("dim_customer", ["customer_key"]),
             ("fact_sales", ["order_id", "line_no"]), ("fact_expense", ["gl_id"]), ("fact_budget", ["date_key", "account_key", "cost_center_key"]),
             ("fact_inventory", ["date_key", "product_key", "warehouse_key"])]:
    check(f"unique grain {t}{k}", not T[t].duplicated(k).any() and T[t][k].notna().all().all())
for child, col, parent in [("fact_sales", "date_key", "dim_date"), ("fact_sales", "product_key", "dim_product"), ("fact_sales", "channel_key", "dim_channel"),
                           ("fact_sales", "warehouse_key", "dim_warehouse"), ("fact_sales", "customer_key", "dim_customer"),
                           ("fact_expense", "date_key", "dim_date"), ("fact_expense", "account_key", "dim_account"),
                           ("fact_expense", "cost_center_key", "dim_cost_center"), ("fact_budget", "date_key", "dim_date"),
                           ("fact_budget", "account_key", "dim_account"), ("fact_budget", "cost_center_key", "dim_cost_center"),
                           ("fact_inventory", "date_key", "dim_date"), ("fact_inventory", "product_key", "dim_product"),
                           ("fact_inventory", "warehouse_key", "dim_warehouse")]:
    check(f"no orphans {child}.{col} -> {parent}", T[child][col].isin(T[parent][col]).all())

# ---- every measure: pandas from the CSVs vs the SQL KPI views (3 periods) ----
VIEWS = {"Net Revenue": "net_revenue", "Gross Units Sold": "gross_units_sold", "Average Order Value": "average_order_value",
         "Return Rate %": "return_rate", "Gross Margin %": "gross_margin", "Revenue YoY %": "revenue_yoy",
         "Operating Expense": "operating_expense", "Expense Variance %": "expense_variance", "Operating Margin %": "operating_margin",
         "Inventory Value": "inventory_value", "Inventory Turns (annualised)": "inventory_turns", "Days of Inventory on Hand": "days_on_hand"}
for period, year, ym in [("All", None, None), ("2024", 2024, None), ("2025", 2025, None), ("2025-01", 2025, "2025-01")]:
    mine = kpis(S, E, B, I, D, year, ym)
    for m, v in VIEWS.items():
        got = con.execute(f"SELECT value FROM v_kpi_{v} WHERE period = ?", (period,)).fetchone()[0]
        got = float("nan") if got is None else got
        check(f"measure {m} [{period}] pandas = SQL view", close(mine[m], got), f"pandas {mine[m]:.6f} sql {got:.6f}")
    base = con.execute("SELECT orders, cogs, budget, avg_inventory, months, days, net_revenue_py FROM v_base WHERE period = ?", (period,)).fetchone()
    for m, g in zip(["Orders", "COGS", "Budget Expense", "Average Inventory", "Months in Filter", "Days in Filter", "Net Revenue Prior Year"], base):
        check(f"supporting {m} [{period}] pandas = SQL", close(mine[m], float("nan") if g is None else g))
    if period == "2025-01":
        check("Jan 2025: Revenue YoY % non-blank, 1 month, 31 days", not pd.isna(mine["Revenue YoY %"]) and mine["Months in Filter"] == 1 and mine["Days in Filter"] == 31)
    if year is None:
        check("measure Net Revenue Prior Year [All] blank", pd.isna(mine["Net Revenue Prior Year"]))
mo = pd.read_sql("SELECT * FROM v_kpi_monthly", con).set_index("year_month").sort_index()
ym = S.merge(D[["date_key", "year_month"]].drop_duplicates(), on="date_key").groupby("year_month")
check("monthly net revenue and COGS pandas = SQL", all(close(a, b) for a, b in zip(ym.net_revenue.sum(), mo.net_revenue)) and all(close(a, b) for a, b in zip(ym.cogs.sum(), mo.cogs)))
check("monthly inventory value pandas = SQL", all(close(a, b) for a, b in zip(I.merge(D[["date_key", "year_month"]], on="date_key").groupby("year_month").inventory_value.sum(), mo.inventory_value)))

# ---- expected_values.md is exactly what the CSVs produce ----
check("expected_values.md = regenerated from CSVs", (P / "expected_values.md").read_text(encoding="utf-8") == expected_values(T))

# ---- files parse and every named column exists ----
json.loads((P / "theme.json").read_text(encoding="utf-8"))
check("theme.json parses", True)
cols = {t: set(df.columns) for t, df in T.items()}
for block in re.split(r"// ===== ", (P / "power_query.m").read_text(encoding="utf-8"))[1:]:
    name = block.split()[0]
    if name == "FolderPath":
        continue
    named = set(re.findall(r'\{"(\w+)", (?:type |Int64)', block))
    check(f"M columns {name}", name in cols and named == cols[name], f"missing {cols.get(name, set()) - named} extra {named - cols.get(name, set())}")
check("M has one block per exported table", set(re.findall(r"// ===== (\w+)", (P / "power_query.m").read_text(encoding="utf-8"))) == set(TABLES) | {"FolderPath"})
def code(f):  # DAX without // comment lines
    return "\n".join(x for x in (P / f).read_text(encoding="utf-8").splitlines() if not x.lstrip().startswith("//"))


names = set(re.findall(r"^(?!VAR )([A-Za-z][A-Za-z %()]*?) =", code("measures.dax"), re.M))
NEW = ["Latest Year", "Revenue YoY Display", "Net Revenue Latest", "Gross Units Latest", "Average Order Value Latest", "Return Rate Latest",
       "Gross Margin Latest", "Operating Margin Latest", "Operating Expense Latest", "Budget Expense Latest", "Expense Variance Latest",
       "Inventory Turns Latest", "Days of Inventory Latest", "Expense vs Budget Text", "Budget Status Word", "Insight Overview", "Insight Sales",
       "Insight Expense", "Insight Inventory", "Variance Colour", "Return Rate Colour", "Gross Margin Colour",
       "Gross Margin All Products", "Category Colour", "Gross Margin Bar Colour"]
check("46 measures in measures.dax (21 model + 25 display)", len(names) == 46, str(len(names)))
check("every Display measure is defined", set(NEW) <= names, f"missing {sorted(set(NEW) - names)}")
disp = "\n".join(x for x in (P / "measures.dax").read_text(encoding="utf-8").split("// ===== Folder: Display")[1].splitlines() if not x.lstrip().startswith("//"))
check("Display section has no hard-coded year", not re.search(r"\b(19|20)\d\d\b", disp))
check("Display section takes the latest year from the data", "CALCULATE ( MAX ( dim_date[year] ), ALL ( dim_date ) )" in disp)
for f in ["measures.dax", "rls_roles.dax"]:
    text = code(f)
    refs = set(re.findall(r"\b(" + "|".join(TABLES) + r")\[(\w+)\]", text))
    bad = sorted(f"{t}[{c}]" for t, c in refs if c not in cols[t])
    check(f"{f} column references exist", not bad, f"{len(refs)} refs, bad {bad}")
    for m in set(re.findall(r"(?<![\w\]])\[([^\]]+)\]", text)):  # bare [x]: a measure, or a column of the block's table in rls_roles.dax
        ok = m in names or any(m in c for c in cols.values())
        check(f"{f} bare reference [{m}] resolves", ok)

# ---- display-only measures: the Python mirror of the DAX against the approved texts typed in the design brief ----
dv = display(T)
APPROVED = {"Insight Overview": "Net revenue reached $9.15M over 24 months; 2025 grew 15.1% on 2024 at a 44.7% gross margin.",
            "Insight Sales": "Wholesale is 60% of revenue at the lowest channel margin, 39.4%; QF-S05 returns 15.4%.",
            "Insight Expense": "Spend ran 1.5% over budget; Online (+7.5%) and Marketplace (+6.2%) are the main overruns.",
            "Insight Inventory": "Stock stands at $710,525, turning 4.95 times a year and covering 73.8 days of sales.",
            "Expense vs Budget Text": "$2.80M vs $2.76M budget", "Budget Status Word": "over budget"}
for n, want in APPROVED.items():
    check(f"display text {n}", dv["text"][n] == want, dv["text"][n])
    if n.startswith("Insight"):
        check(f"{n} under 95 characters", len(want) <= 95, str(len(want)))
# single visible channel (Channel Manager role, Online): neutral wording, numbers recomputed here from the CSVs
on = S[S.channel_key == int(T["dim_channel"].set_index("channel_name").channel_key["Online"])]
r = on.merge(T["dim_product"][["product_key", "sku"]], on="product_key").groupby("sku").quantity.agg(lambda q: -q[q < 0].sum() / q[q > 0].sum())
check("Insight Sales, Online only", insight_sales(T, "Online") == f"Online margin is {1 - on.cogs.sum() / on.net_revenue.sum():.1%}; {r.idxmax()} returns {r.max():.1%}."
      and insight_sales(T, "Online").startswith("Online margin is 49.9%; "), insight_sales(T, "Online"))
REF = {"Net Revenue": "2025: $4.90M", "Gross Units Sold": "2025: 85,601", "Average Order Value": "2025: $375.62", "Return Rate %": "2025: 6.1%",
       "Gross Margin %": "2025: 44.7%", "Operating Margin %": "2025: 14.6%", "Operating Expense": "2025: $1.48M", "Budget Expense": "2025: $1.46M",
       "Expense Variance %": "2025: 1.5%", "Inventory Turns (annualised)": "2025: 4.89", "Days of Inventory on Hand": "2025: 74.6"}
check("latest-year reference texts (11)", dv["ref"] == REF, str(dv["ref"]))
mine = {y: kpis(S, E, B, I, D, y) for y in (None, 2024, 2025)}
check("Revenue YoY % stays blank at the whole period", pd.isna(mine[None]["Revenue YoY %"]))
check("Revenue YoY Display whole period = 2025 YoY = 15.1%", close(dv["yoy_display"], mine[2025]["Revenue YoY %"]) and f"{dv['yoy_display']:.1%}" == "15.1%")
check("Revenue YoY Display stays blank for 2024 (single year selected)", pd.isna(mine[2024]["Revenue YoY %"]))
check("Gross Margin All Products at the whole period = 44.0%", f"{mine[None]['Gross Margin %']:.1%}" == "44.0%", f"{mine[None]['Gross Margin %']:.4f}")
check("channel gross margins 39.4 / 49.9 / 51.4", [f"{dv['channel_gm'][c]:.1%}" for c in ["Wholesale", "Online", "Marketplace"]] == ["39.4%", "49.9%", "51.4%"])
check("monthly variance extremes Dec 25 +3.3%, Sep 24 -0.4%", (dv["month_var_max"][0], f"{dv['month_var_max'][1]:+.1%}", dv["month_var_min"][0], f"{dv['month_var_min'][1]:+.1%}") == ("2025-12", "+3.3%", "2024-09", "-0.4%"))
check("2025 turns 4.89 and days 74.6", (f"{mine[2025]['Inventory Turns (annualised)']:.2f}", f"{mine[2025]['Days of Inventory on Hand']:.1f}") == ("4.89", "74.6"))
check("Wholesale is both the top-revenue and the lowest-margin channel (so the P2 sentence is the same either way)",
      S.merge(T["dim_channel"], on="channel_key").groupby("channel_name").net_revenue.sum().idxmax() == "Wholesale" and dv["channel_gm"].idxmin() == "Wholesale")

print("\nALL PASS" if not fails else f"\nFAILED: {fails}")
sys.exit(1 if fails else 0)

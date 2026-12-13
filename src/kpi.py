"""Pandas hand calculation of every KPI and of the RLS role filters. One place, used by check.py, verify_export.py,
export_tables.py (expected values) and the tests. Formulas follow business-documents/2-kpi-dictionary.md.
A DAX 'blank' is NaN here."""
import pandas as pd

NAN = float("nan")
# measure name -> (key in kpis() output, display format as a Power BI card would show it)
FORMATS = {"Net Revenue": "${:,.0f}", "Gross Units Sold": "{:,.0f}", "Average Order Value": "${:,.2f}", "Return Rate %": "{:.1%}",
           "Gross Margin %": "{:.1%}", "Revenue YoY %": "{:.1%}", "Operating Expense": "${:,.0f}", "Budget Expense": "${:,.0f}",
           "Expense Variance %": "{:.1%}", "Operating Margin %": "{:.1%}", "Inventory Value": "${:,.0f}",
           "Inventory Turns (annualised)": "{:.2f}", "Days of Inventory on Hand": "{:.1f}", "Rejected Rows": "{:,.0f}", "Net Revenue Prior Year": "${:,.0f}", "Average Inventory": "${:,.0f}",
           "Months in Filter": "{:.0f}", "Days in Filter": "{:.0f}"}


def fmt(measure, v):
    return "(blank)" if v is None or pd.isna(v) else FORMATS[measure].format(v)


def _sum(x):  # DAX SUM over no rows is blank
    return NAN if len(x) == 0 else float(x.sum())


def z(x):  # DAX arithmetic treats a blank as 0
    return 0.0 if pd.isna(x) else x


def _div(a, b):  # DAX DIVIDE: blank when the denominator is 0 or blank
    return NAN if pd.isna(a) or pd.isna(b) or b == 0 else a / b


def kpis(S, E, B, I, D, year=None, year_month=None):
    """S sales(date_key, order_id, quantity, net_revenue, cogs), E expense(date_key, amount), B budget(date_key, budget_amount),
    I inventory(date_key, inventory_value), D dim_date(date_key, year, year_month). year=None and year_month=None means the whole period."""
    d = D if year is None else D[D.year == year]
    d = d if year_month is None else d[d.year_month == year_month]
    ok = lambda f: f[f.date_key.isin(d.date_key)]
    s, e, b, i = ok(S), ok(E), ok(B), ok(I)
    nr, cogs, opex, bud = _sum(s.net_revenue), _sum(s.cogs), _sum(e.amount), _sum(b.budget_amount)
    gross = _sum(s.quantity[s.quantity > 0])
    ret = -_sum(s.quantity[s.quantity < 0])
    orders = s.loc[s.quantity > 0, "order_id"].nunique()
    # prior year exists only when every month of the filter, shifted back 12 months, lies inside the data
    # (so the whole period, 2024 and any 2024 month are blank)
    prior = {f"{int(x[:4]) - 1}{x[4:]}" for x in d.year_month.unique()}
    py = _sum(S[S.date_key.isin(D[D.year_month.isin(prior)].date_key)].net_revenue) if prior <= set(D.year_month) else NAN
    monthly = i.groupby("date_key").inventory_value.sum()  # one total per month-end in the filter
    avg_inv = NAN if monthly.empty else float(monthly.mean())
    out = {"Net Revenue": nr, "Gross Units Sold": gross, "Returned Units": ret, "Return Rate %": _div(ret, gross), "Orders": float(orders) or NAN,
           "Average Order Value": _div(nr, orders), "COGS": cogs, "Gross Margin %": _div(nr - cogs, nr), "Net Revenue Prior Year": py,
           "Revenue YoY %": _div(nr - py, py), "Operating Expense": opex, "Budget Expense": bud,
           "Expense Variance %": _div(opex - bud, bud), "Operating Margin %": _div(z(nr) - z(cogs) - z(opex), nr),
           "Inventory Value": NAN if monthly.empty else float(monthly.sort_index().iloc[-1]),
           "Average Inventory": avg_inv, "Months in Filter": float(d.year_month.nunique()), "Days in Filter": float(len(d))}
    out["Inventory Turns (annualised)"] = _div(cogs, avg_inv) * 12 / out["Months in Filter"] if out["Months in Filter"] else NAN
    out["Days of Inventory on Hand"] = _div(avg_inv, _div(cogs, out["Days in Filter"]))
    return out


def rls_scope(T, role, upn):
    """What a user sees under one role. T holds fact_sales, fact_expense, fact_budget, fact_inventory, dim_cost_center,
    security_user_access, rejected_rows. Mirrors powerbi/rls_roles.dax filter by filter. Returns (S, E, B, I, rejected_count)."""
    S, E, B, I, cc, ua, rej = (T[k] for k in ["fact_sales", "fact_expense", "fact_budget", "fact_inventory", "dim_cost_center",
                                              "security_user_access", "rejected_rows"])
    if role == "Full":
        return S, E, B, I, len(rej)
    mine = ua[(ua.user_upn == upn) & (ua.role == role)]
    if role == "Channel":
        ch = set(mine.channel_key.dropna())
        wh = set(T["dim_warehouse"].warehouse_key) if len(mine) else set()  # dim_warehouse: NOT ISEMPTY(mapping rows)
        keys = set(cc[(cc.cost_center_type == "Channel") & cc.linked_channel_key.isin(ch)].cost_center_key)
        S = S[S.channel_key.isin(ch) & S.warehouse_key.isin(wh)]
    else:
        wh = set(mine.warehouse_key.dropna())
        keys = set(cc[(cc.cost_center_type == "Warehouse") & cc.linked_warehouse_key.isin(wh)].cost_center_key)
        S = S[S.warehouse_key.isin(wh)]
    return S, E[E.cost_center_key.isin(keys)], B[B.cost_center_key.isin(keys)], I[I.warehouse_key.isin(wh)], 0  # rejected_rows: FALSE()


# ---- display-only measures (powerbi/measures.dax, folder Display). Mirrors the DAX at the whole-period view. ----
def _m(v):  # FORMAT ( v, "$#,##0,,.00" ) & "M"
    return f"${v / 1e6:.2f}M"


def _channels(T, only=None):
    sp = T["fact_sales"].merge(T["dim_channel"], on="channel_key")
    if only:
        sp = sp[sp.channel_name == only]
    ch = sp.groupby("channel_name").apply(lambda g: pd.Series({"rev": g.net_revenue.sum(), "gm": 1 - g.cogs.sum() / g.net_revenue.sum()}), include_groups=False)
    sk = sp.merge(T["dim_product"][["product_key", "sku"]], on="product_key").groupby("sku").apply(
        lambda g: -g.quantity[g.quantity < 0].sum() / g.quantity[g.quantity > 0].sum(), include_groups=False)
    return ch, sk


def insight_sales(T, only=None):
    """Insight Sales. only = the one visible channel (Channel Manager role): neutral wording, as in the DAX."""
    ch, sk = _channels(T, only)
    low = ch.gm.idxmin()
    sku = f"{sk.idxmax()} returns {sk.max():.1%}."
    if len(ch) == 1:
        return f"{low} margin is {ch.gm[low]:.1%}; {sku}"
    return f"{low} is {ch.rev[low] / ch.rev.sum():.0%} of revenue at the lowest channel margin, {ch.gm[low]:.1%}; {sku}"


def display(T):
    """Reference texts, Revenue YoY Display, the four insight sentences, channel margins and monthly variance extremes."""
    S, E, B, I, D = (T[k] for k in ["fact_sales", "fact_expense", "fact_budget", "fact_inventory", "dim_date"])
    k = kpis(S, E, B, I, D)
    y = int(D.year.max())  # Latest Year: CALCULATE ( MAX ( dim_date[year] ), ALL ( dim_date ) )
    ky = kpis(S, E, B, I, D, y)
    yoy = k["Revenue YoY %"]
    if pd.isna(yoy):  # Revenue YoY Display: whole period, so latest year against the one before
        yoy = ky["Revenue YoY %"]
    ref = {"Net Revenue": _m(ky["Net Revenue"])}
    for m in ["Gross Units Sold", "Average Order Value", "Return Rate %", "Gross Margin %", "Operating Margin %", "Expense Variance %",
              "Inventory Turns (annualised)", "Days of Inventory on Hand"]:
        ref[m] = fmt(m, ky[m])
    ref.update({"Operating Expense": _m(ky["Operating Expense"]), "Budget Expense": _m(ky["Budget Expense"])})
    ref = {m: None if pd.isna(ky[m]) else f"{y}: {v}" for m, v in ref.items()}  # a Latest measure is blank when its value is blank
    var = k["Expense Variance %"]
    cc = T["dim_cost_center"].set_index("cost_center_key").cost_center_name
    ev = E.groupby("cost_center_key").amount.sum().rename(index=cc)
    bv = B.groupby("cost_center_key").budget_amount.sum().rename(index=cc)
    over = ((ev - bv) / bv)[lambda s: s > 0].sort_values(ascending=False).head(2)
    assert pd.isna(var) or len(over) == 2, "mirror covers the two-overrun sentence only"  # the DAX also has the 0 and 1 overrun branches
    tail = "" if pd.isna(var) else f"; {over.index[0]} ({over.iloc[0]:+.1%}) and {over.index[1]} ({over.iloc[1]:+.1%}) are the main overruns"
    mo = k["Months in Filter"]
    text = {
        "Insight Overview": None if pd.isna(k["Net Revenue"]) else f"Net revenue reached {_m(k['Net Revenue'])} over {mo:.0f} months; {y} grew {yoy:.1%} on {y - 1} at a {ky['Gross Margin %']:.1%} gross margin.",
        "Insight Sales": None if S.empty else insight_sales(T),
        "Insight Expense": None if pd.isna(var) else f"Spend ran {abs(var):.1%} {'under' if var < 0 else 'over'} budget{tail}.",
        "Insight Inventory": None if pd.isna(k["Inventory Value"]) else f"Stock stands at {fmt('Inventory Value', k['Inventory Value'])}, turning {k['Inventory Turns (annualised)']:.2f} times a year "
                             f"and covering {k['Days of Inventory on Hand']:.1f} days of sales.",
        "Expense vs Budget Text": None if pd.isna(k["Operating Expense"]) else f"{_m(k['Operating Expense'])} vs {_m(k['Budget Expense'])} budget",
        "Budget Status Word": None if pd.isna(var) else "over budget" if var > 0 else "under budget" if var < 0 else "on budget"}
    ym = E.merge(D[["date_key", "year_month"]], on="date_key").groupby("year_month").amount.sum()
    bm = B.merge(D[["date_key", "year_month"]], on="date_key").groupby("year_month").budget_amount.sum()
    mv = ((ym - bm) / bm).dropna()
    if S.empty or mv.empty:  # no data in scope: only the blank texts and references are defined
        return {"latest_year": y, "yoy_display": yoy, "ref": ref, "text": text}
    ch, _ = _channels(T)
    return {"latest_year": y, "yoy_display": yoy, "ref": ref, "text": text, "channel_gm": ch.gm, "month_var_max": (mv.idxmax(), mv.max()), "month_var_min": (mv.idxmin(), mv.min())}

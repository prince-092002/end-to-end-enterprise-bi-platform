"""Seeded synthetic raw data for the fictional brand Quillfern Home (USD, Jan 2024 - Dec 2025).
Writes data/raw/*.csv, plants known defects in sales_order_lines and asserts their counts.
Usage: python src/generate.py"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SEED = 1  # published seed
# Planted defects (counts are inputs; main() asserts the written files contain exactly these)
PLANTED = {"duplicate": 120, "empty channel": 90, "unknown SKU": 60, "sku_variant_lines": 1500, "sku_variant_products": 12}

CATS = {  # prefix, price range, unit-cost share of list price
    "Kitchen": ("K", (12, 60), (0.42, 0.50)), "Bath": ("B", (10, 70), (0.38, 0.46)),
    "Living": ("L", (25, 150), (0.50, 0.58)), "Bedroom": ("S", (30, 180), (0.44, 0.52))}
NAMES = {"Kitchen": ["Mixing Bowl", "Chef Knife", "Cutting Board", "Dish Rack", "Spice Jar", "Teapot", "Colander", "Apron"],
         "Bath": ["Bath Towel", "Hand Towel", "Soap Dish", "Shower Curtain", "Bath Mat", "Laundry Basket", "Tumbler", "Robe"],
         "Living": ["Throw Pillow", "Floor Lamp", "Wall Mirror", "Throw Blanket", "Vase", "Picture Frame", "Candle Set", "Side Table"],
         "Bedroom": ["Duvet Cover", "Pillowcase Set", "Fitted Sheet", "Bed Throw", "Bedside Lamp", "Quilt", "Mattress Topper", "Valet Stand"]}
STYLES = ["Linen", "Oak", "Slate", "Fern", "Ash", "Sage", "Cedar", "Pearl"]
CHANNELS = {  # orders/month in 2024, lines per order (poisson mean + 1), qty rule, discount choices, return prob, warehouse East share, yearly growth
    "Online": dict(orders=450, lines=0.8, disc=([0, .05, .10, .15], [.6, .15, .15, .10]), ret=.07, east=.6, growth=1.06),
    "Wholesale": dict(orders=50, lines=3.5, disc=([.15, .20, .25, .30], [.3, .3, .25, .15]), ret=.06, east=.5, growth=1.05),
    "Marketplace": dict(orders=450, lines=0.4, disc=([0, .05, .10], [.7, .2, .1]), ret=.07, east=.45, growth=1.20)}
SEASON = np.array([.85, .85, .95, .95, 1.0, .95, .9, .95, 1.0, 1.1, 1.35, 1.35])
SEASON = SEASON / SEASON.mean()
# account_code, name, group
ACCOUNTS = [(6100, "Sales salaries", "People"), (6110, "Corporate salaries", "People"), (6120, "Warehouse labour", "People"),
            (6200, "Advertising", "Marketing"), (6210, "Promotions", "Marketing"),
            (6300, "Sales commissions", "Selling"), (6310, "Marketplace fees", "Selling"),
            (6400, "Warehouse rent", "Facilities"), (6410, "Office rent", "Facilities"), (6430, "Packaging", "Operations"),
            (6500, "Software", "Administration"), (6510, "Professional fees", "Administration"), (6520, "Insurance", "Administration")]
COST_CENTERS = [("Online", "Channel", "Online", ""), ("Wholesale", "Channel", "Wholesale", ""), ("Marketplace", "Channel", "Marketplace", ""),
                ("East", "Warehouse", "", "East"), ("West", "Warehouse", "", "West"), ("Corporate", "Corporate", "", "")]
# cost centre -> {account: (share of the base revenue, bias vs budget)}; base = channel / warehouse revenue; Corporate = share of average monthly company revenue
SPEND = {"Online": {6100: (.03, 0), 6200: (.09, .12), 6210: (.03, .02)},
         "Wholesale": {6100: (.03, -.04), 6300: (.03, -.03), 6210: (.015, -.05)},
         "Marketplace": {6310: (.12, .06), 6200: (.05, .03)},
         "East": {6120: (.06, .05), 6400: (.03, 0), 6430: (.02, .01)},
         "West": {6120: (.06, -.02), 6400: (.03, 0), 6430: (.02, -.01)},
         "Corporate": {6110: (.035, 0), 6410: (.015, 0), 6500: (.01, .10), 6510: (.01, .03), 6520: (.01, 0)}}
USERS = [("channel.online@quillfern.example", "Channel", "Online", ""), ("channel.wholesale@quillfern.example", "Channel", "Wholesale", ""),
         ("channel.marketplace@quillfern.example", "Channel", "Marketplace", ""), ("warehouse.east@quillfern.example", "Warehouse", "", "East"),
         ("warehouse.west@quillfern.example", "Warehouse", "", "West"), ("finance.controller@quillfern.example", "Full", "", ""),
         ("executive@quillfern.example", "Full", "", ""), ("analyst@quillfern.example", "Full", "", "")]  # unmapped.user is deliberately absent
MONTHS = pd.period_range("2024-01", "2025-12", freq="M")


def make_products(rng):
    rows = []
    for cat, (px, (lo, hi), (c0, c1)) in CATS.items():
        for i in range(15):
            price = round(float(rng.uniform(lo, hi)), 2)
            rows.append(dict(sku=f"QF-{px}{i + 1:02d}", product_name=f"{STYLES[i % 8]} {NAMES[cat][i % 8]}", category=cat,
                             unit_cost=round(price * float(rng.uniform(c0, c1)), 2), list_price=price, active=int(rng.random() > .05)))
    p = pd.DataFrame(rows)
    p["return_mult"] = rng.choice([.5, 1, 1, 1, 2.5], len(p)) * p.category.map({"Bedroom": 1.3}).fillna(1)  # not written; drives returns
    p["weight"] = rng.lognormal(0, .8, len(p))
    return p


def make_customers(rng):
    seg = ["Consumer"] * 300 + ["Retail partner"] * 40 + ["Marketplace shopper"] * 120
    return pd.DataFrame(dict(customer_id=[f"C{i + 1:04d}" for i in range(len(seg))], segment=seg))


def make_sales(rng, P, C):
    rows = []
    n = 0
    seg_of = {"Online": "Consumer", "Wholesale": "Retail partner", "Marketplace": "Marketplace shopper"}
    for m in MONTHS:
        for ch, c in CHANNELS.items():
            f = c["growth"] ** (((m.year - 2024) * 12 + m.month - 6.5) / 12)  # smooth growth: 2025 runs ~growth x 2024
            n_orders = rng.poisson(c["orders"] * SEASON[m.month - 1] * f)
            cust = C[C.segment == seg_of[ch]].customer_id.to_numpy()
            for _ in range(n_orders):
                n += 1
                day = int(rng.integers(1, m.days_in_month + 1))
                date = f"{m.year}-{m.month:02d}-{day:02d}"
                wh = "East" if rng.random() < c["east"] else "West"
                cid = cust[min(int(rng.zipf(1.6)) - 1, len(cust) - 1)] if ch == "Online" else rng.choice(cust)
                k = min(1 + rng.poisson(c["lines"]), len(P))
                skus = rng.choice(len(P), size=k, replace=False, p=P.weight / P.weight.sum())
                dsc = rng.choice(c["disc"][0], p=c["disc"][1]) if not (ch == "Online" and m.month in (11, 12) and rng.random() < .3) else .20
                for ln, si in enumerate(skus, 1):
                    q = 6 * (1 + rng.poisson(2)) if ch == "Wholesale" else 1 + rng.poisson(.6)
                    price = round(P.list_price[si] * (1.03 if m.year == 2025 else 1), 2)
                    rows.append([f"SO{n:06d}", ln, date, P.sku[si], int(q), price, float(dsc), ch, wh, cid, si])
    s = pd.DataFrame(rows, columns=["order_id", "line_no", "order_date", "sku", "quantity", "unit_price", "discount_rate", "channel", "warehouse", "customer_id", "_pi"])
    # returns: negative-quantity lines dated on the return date (valid rows, not defects)
    p_ret = s.channel.map({k: v["ret"] for k, v in CHANNELS.items()}) * P.return_mult.to_numpy()[s._pi]
    r = s[rng.random(len(s)) < p_ret].copy()
    part = (r.channel == "Wholesale").to_numpy()
    r["quantity"] = -np.where(part, np.maximum(1, np.round(r.quantity * rng.uniform(.3, 1, len(r)))), r.quantity).astype(int)
    r["line_no"] += 100
    r["order_date"] = (pd.to_datetime(r.order_date) + pd.to_timedelta(rng.integers(5, 31, len(r)), unit="D")).dt.strftime("%Y-%m-%d")
    r = r[r.order_date <= "2025-12-31"]
    return pd.concat([s, r], ignore_index=True)


def plant_defects(s, rng):
    """Defects go on disjoint rows so every count is exact. Returns the raw sales frame."""
    s = s.drop(columns="_pi").copy()
    pos = s.index[s.quantity > 0].to_numpy()
    pick = rng.choice(pos, PLANTED["empty channel"] + PLANTED["unknown SKU"] + PLANTED["duplicate"], replace=False)
    e, o, d = np.split(pick, [PLANTED["empty channel"], PLANTED["empty channel"] + PLANTED["unknown SKU"]])
    rest = np.setdiff1d(s.index, pick)
    v = rng.choice(rest, PLANTED["sku_variant_lines"], replace=False)
    s.loc[e, "channel"] = ""
    s.loc[o, "sku"] = [f"QF-X{i + 1:03d}" for i in range(len(o))]
    s.loc[v, "sku"] = [(x.lower(), f" {x} ", f"{x} ", f"{x.lower()} ")[i % 4] for i, x in enumerate(s.sku[v])]
    dup = s.loc[d]
    # duplicates sit after their original; stable sort keeps first occurrence first
    return pd.concat([s, dup]).sort_values(["order_date", "order_id", "line_no"], kind="mergesort").reset_index(drop=True)


def make_gl(rng, sales_clean):
    """Budget first (cost share x that month's revenue), actual = budget x (1 + bias + noise), split into 1-3 ledger lines."""
    s = sales_clean.assign(rev=sales_clean.quantity * sales_clean.unit_price * (1 - sales_clean.discount_rate), ym=sales_clean.order_date.str[:7])
    chrev = s.groupby(["ym", "channel"]).rev.sum()
    whrev = s.groupby(["ym", "warehouse"]).rev.sum()
    totrev = s.groupby("ym").rev.sum()
    avg = totrev.mean()
    bud, gl = [], []
    for m in MONTHS:
        ym = str(m)
        for cc, accts in SPEND.items():
            for acct, (share, bias) in accts.items():
                base = avg * (1.04 if m.year == 2025 else 1) if cc == "Corporate" else (chrev if cc in CHANNELS else whrev)[(ym, cc)]
                b = round(float(share * base * rng.uniform(.97, 1.03)), -1)  # budget rounded to $10
                bud.append([f"{ym}-01", acct, cc, b])
                actual = round(b * (1 + bias + float(rng.normal(0, .03))), 2)
                k = int(rng.integers(1, 4))
                cuts = np.round(np.diff(np.concatenate([[0], np.sort(rng.random(k - 1)), [1]])) * actual, 2)
                cuts[-1] = round(actual - cuts[:-1].sum(), 2)  # lines add up to the cent
                for a in cuts:
                    gl.append([f"{ym}-{int(rng.integers(1, m.days_in_month + 1)):02d}", acct, cc, float(a)])
    g = pd.DataFrame(gl, columns=["posting_date", "account_code", "cost_center", "amount"]).sort_values("posting_date", kind="mergesort").reset_index(drop=True)
    g.insert(0, "gl_id", [f"GL{i + 1:06d}" for i in range(len(g))])
    return g, pd.DataFrame(bud, columns=["month", "account_code", "cost_center", "budget_amount"])


def make_inventory(rng, P, sales_clean):
    """Month-end units = ~2.2 months of forward demand for that SKU and warehouse, so turns land near 5 a year."""
    pos = sales_clean[sales_clean.quantity > 0].assign(ym=sales_clean.order_date.str[:7])
    d = pos.groupby(["sku", "warehouse", "ym"]).quantity.sum()
    rows = []
    for m in MONTHS:
        nxt = [str(m + i) for i in (1, 2, 3)]
        if m.year == 2025 and m.month > 9:
            nxt = [str(m - i) for i in (0, 1, 2)]  # no future months left: use the trailing three
        for sku in P.sku:
            for wh in ("East", "West"):
                dem = np.mean([d.get((sku, wh, x), 0) for x in nxt])
                rows.append([m.to_timestamp(how="end").strftime("%Y-%m-%d"), sku, wh, int(round(dem * 2.2 * float(rng.uniform(.85, 1.15))))])
    return pd.DataFrame(rows, columns=["month_end_date", "sku", "warehouse", "units_on_hand"])


def main():
    rng = np.random.default_rng(SEED)
    out = ROOT / "data" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    P, C = make_products(rng), make_customers(rng)
    clean = make_sales(rng, P, C)
    sales_clean = clean.drop(columns="_pi")
    gl, bud = make_gl(rng, sales_clean)
    inv = make_inventory(rng, P, sales_clean)
    raw = plant_defects(clean, rng)
    # product master has its own SKU variants (staging fixes them)
    pw = P[["sku", "product_name", "category", "unit_cost", "list_price", "active"]].copy()
    vi = rng.choice(len(pw), PLANTED["sku_variant_products"], replace=False)
    pw.loc[vi, "sku"] = [(x.lower(), f" {x} ", f"{x} ")[i % 3] for i, x in enumerate(pw.sku[vi])]
    for name, df in {"sales_order_lines": raw, "products": pw, "customers": C, "gl_expenses": gl, "budget": bud, "inventory_month_end": inv,
                     "accounts": pd.DataFrame(ACCOUNTS, columns=["account_code", "account_name", "account_group"]),
                     "cost_centers": pd.DataFrame(COST_CENTERS, columns=["cost_center", "cost_center_type", "linked_channel", "linked_warehouse"]),
                     "user_access": pd.DataFrame(USERS, columns=["user_upn", "role", "channel", "warehouse"])}.items():
        df.to_csv(out / f"{name}.csv", index=False)
    # asserts: the planted counts are exactly what the files contain
    r = pd.read_csv(out / "sales_order_lines.csv", dtype=str, keep_default_na=False)
    prod = set(pw.sku.str.strip().str.upper())
    assert r.duplicated().sum() == PLANTED["duplicate"], "duplicates"
    assert (r.channel == "").sum() == PLANTED["empty channel"], "empty channel"
    assert (~r.sku.str.strip().str.upper().isin(prod)).sum() == PLANTED["unknown SKU"], "orphan SKUs"
    assert (r.sku != r.sku.str.strip().str.upper()).sum() == PLANTED["sku_variant_lines"], "SKU variant lines"
    assert (pw.sku != pw.sku.str.strip().str.upper()).sum() == PLANTED["sku_variant_products"], "product SKU variants"
    assert (r.quantity.astype(int) < 0).sum() > 0 and len(pw) == 60
    print(f"raw sales lines {len(r)}, returns {(r.quantity.astype(int) < 0).sum()}, gl {len(gl)}, budget {len(bud)}, inventory {len(inv)}; planted counts verified")


if __name__ == "__main__":
    main()

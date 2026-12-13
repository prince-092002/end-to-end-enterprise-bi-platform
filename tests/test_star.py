"""No duplicate keys at each table's grain, and every fact key finds its dimension row."""
import pytest

GRAIN = {"fact_sales": ["order_id", "line_no"], "fact_expense": ["gl_id"], "fact_budget": ["date_key", "account_key", "cost_center_key"],
         "fact_inventory": ["date_key", "product_key", "warehouse_key"], "dim_date": ["date_key"], "dim_product": ["product_key"],
         "dim_account": ["account_key"], "dim_cost_center": ["cost_center_key"], "dim_customer": ["customer_key"]}


@pytest.mark.parametrize("table", GRAIN)
def test_grain_is_unique(T, table):
    assert not T[table].duplicated(GRAIN[table]).any()


def test_fact_keys_exist_in_dimensions(T):
    for fact, col, dim in [("fact_sales", "product_key", "dim_product"), ("fact_sales", "channel_key", "dim_channel"),
                           ("fact_sales", "warehouse_key", "dim_warehouse"), ("fact_expense", "cost_center_key", "dim_cost_center"),
                           ("fact_inventory", "product_key", "dim_product"), ("fact_budget", "account_key", "dim_account")]:
        assert T[fact][col].isin(T[dim][col]).all(), (fact, col)


def test_budget_is_first_of_month_and_stock_is_month_end(T):
    d = T["dim_date"].set_index("date_key")
    assert d.loc[T["fact_budget"].date_key].date.str.endswith("-01").all()
    assert (d.loc[T["fact_inventory"].date_key].month_end_flag == 1).all()

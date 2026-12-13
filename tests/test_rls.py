"""RLS filter logic simulated in pandas (src/kpi.py rls_scope mirrors powerbi/rls_roles.dax): positive and deny tests per role."""
import pytest

from kpi import rls_scope

UNMAPPED = "unmapped.user@quillfern.example"


def name(T, dim, key, col):
    return T[dim].set_index(key)[col]


def scope(T, role, upn):
    S, E, B, I, n = rls_scope(T, role, upn)
    ch, wh, cc = name(T, "dim_channel", "channel_key", "channel_name"), name(T, "dim_warehouse", "warehouse_key", "warehouse_name"), name(T, "dim_cost_center", "cost_center_key", "cost_center_name")
    return dict(ch=set(S.channel_key.map(ch)), wh_sales=set(S.warehouse_key.map(wh)), wh_stock=set(I.warehouse_key.map(wh)),
                cc=set(E.cost_center_key.map(cc)), cc_bud=set(B.cost_center_key.map(cc)), rev=S.net_revenue.sum(), rej=n)


@pytest.mark.parametrize("user,mine", [("channel.online", "Online"), ("channel.wholesale", "Wholesale"), ("channel.marketplace", "Marketplace")])
def test_channel_manager(T, user, mine):
    r = scope(T, "Channel", f"{user}@quillfern.example")
    assert r["ch"] == {mine}                                   # positive: own channel
    assert r["cc"] == r["cc_bud"] == {mine}                    # own cost centre only
    assert "Corporate" not in r["cc"]                          # deny: no Corporate cost (UAT-06)
    assert r["wh_stock"] == {"East", "West"}                   # all inventory
    assert r["rej"] == 0                                       # rejected_rows hidden
    own = T["fact_sales"][T["fact_sales"].channel_key.map(name(T, "dim_channel", "channel_key", "channel_name")) == mine].net_revenue.sum()
    assert r["rev"] == pytest.approx(own)


@pytest.mark.parametrize("user,mine,other", [("warehouse.east", "East", "West"), ("warehouse.west", "West", "East")])
def test_warehouse_manager(T, user, mine, other):
    r = scope(T, "Warehouse", f"{user}@quillfern.example")
    assert r["wh_sales"] == r["wh_stock"] == {mine}            # positive; deny: no other warehouse sales or stock (UAT-08)
    assert r["cc"] == r["cc_bud"] == {mine}                    # deny: no other cost centre, no Corporate
    assert other not in r["wh_sales"] | r["wh_stock"] | r["cc"]
    assert r["rej"] == 0


@pytest.mark.parametrize("user", ["finance.controller", "executive", "analyst"])
def test_full_access_sees_everything_including_corporate(T, user):
    r = scope(T, "Full", f"{user}@quillfern.example")
    assert "Corporate" in r["cc"] and r["rev"] == pytest.approx(T["fact_sales"].net_revenue.sum()) and r["rej"] == len(T["rejected_rows"]) > 0


@pytest.mark.parametrize("role", ["Channel", "Warehouse"])
def test_unmapped_user_sees_nothing(T, role):
    S, E, B, I, n = rls_scope(T, role, UNMAPPED)
    assert len(S) == len(E) == len(B) == len(I) == n == 0


def test_manager_under_the_other_role_sees_nothing(T):
    # a channel manager has no Warehouse mapping, so the Warehouse Manager role gives no keys, and the reverse
    assert all(len(x) == 0 for x in rls_scope(T, "Warehouse", "channel.online@quillfern.example")[:4])
    assert all(len(x) == 0 for x in rls_scope(T, "Channel", "warehouse.east@quillfern.example")[:4])

"""Display-only text measures return blank (None) when the scope has no data: an unmapped user under RLS."""
from kpi import display, rls_scope


def test_text_measures_blank_for_unmapped_user(T):
    S, E, B, I, _ = rls_scope(T, "Channel", "unmapped.user@quillfern.example")
    assert S.empty and E.empty and B.empty and I.empty
    d = display({**T, "fact_sales": S, "fact_expense": E, "fact_budget": B, "fact_inventory": I})
    assert all(v is None for v in d["text"].values()), d["text"]
    assert all(v is None for v in d["ref"].values()), d["ref"]


def test_text_measures_not_blank_with_data(T):
    d = display(T)
    assert all(v for v in d["text"].values()) and all(v for v in d["ref"].values())

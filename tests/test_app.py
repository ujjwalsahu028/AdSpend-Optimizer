from io import StringIO
from contextlib import closing

import pandas as pd
import numpy as np
import streamlit as st
from streamlit.testing.v1 import AppTest
from src.database import build


def test_navigation(monkeypatch):
    files = {}
    download = st.download_button

    def record(label, data, name, mime, **kwargs):
        assert name.endswith(".csv") and mime == "text/csv"
        files[name] = pd.read_csv(StringIO(data))
        assert not files[name].empty
        return download(label, data, name, mime, **kwargs)

    monkeypatch.setattr(st, "download_button", record)
    app = AppTest.from_file("app.py", default_timeout=90).run()
    assert not app.exception
    assert len(app.radio[0].options) == 11
    with closing(build()) as db:
        spend, revenue, acquired, orders = db.execute("""
            SELECT (SELECT sum(spend_cents) FROM daily_performance)/100.0,
            sum(amount_cents)/100.0, count(distinct customer_id), count(*) FROM orders
        """).fetchone()
        expected = pd.read_sql_query(
            """
            WITH t AS (
              SELECT campaign,sum(spend_cents)/100.0 s, sum(revenue) r,
                     sum(acquired) n,sum(clicks) c,sum(impressions) i,
                     sum(leads) l,sum(purchases) p FROM facts GROUP BY campaign
            )
            SELECT campaign,s spend,r revenue,p conversions,n acquired,p-n repeat_orders,
                   c clicks,i impressions,l leads,1.0*c/i CTR,s/c CPC,1000*s/i CPM,
                   1.0*p/c CVR,s/l CPL,s/p CPA,s/n CAC,r/s ROAS,
                   0.4*r-s contribution,(0.4*r-s)/s ROI,
                   dense_rank() OVER (ORDER BY r/s DESC) rank
            FROM t
        """,
            db,
            index_col="campaign",
        )
    assert [m.value for m in app.metric] == [
        f"{spend:,.0f}",
        f"{revenue:,.0f}",
        f"{revenue / spend:.2f}×",
        f"{spend / acquired:,.2f}",
    ]
    for name in app.radio[0].options[1:]:
        app.radio[0].set_value(name).run()
        assert not app.exception, name
        assert app.title[0].value == name
        assert any("Synthetic" in c.value for c in app.caption)
        if name in ["Budget Optimizer", "Scenario Comparison"]:
            assert "Hypothetical" in app.info[0].value
    actual = files["campaign_ranking.csv"].set_index("campaign")
    pd.testing.assert_frame_equal(
        actual.loc[expected.index, expected.columns],
        expected,
        check_dtype=False,
        rtol=1e-9,
        atol=1e-7,
    )
    assert files["monthly_report.csv"].conversions.sum() == orders
    allocation = files["hypothetical_allocations.csv"]
    plan = allocation[allocation.scenario == "Optimized"]
    assert plan.feasible.all() and round(plan.spend.sum(), 2) == 100000
    totals = files["scenario_totals.csv"].set_index("scenario")
    for key in ["contribution", "conversions", "revenue", "spend"]:
        np.testing.assert_allclose(
            allocation.groupby("scenario")[key].sum(), totals.sort_index()[key]
        )

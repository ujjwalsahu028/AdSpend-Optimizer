import pytest
import pandas as pd
from src.config import ROOT
from src.database import build, query, generate
from src.data_validation import validate
from src.metrics import report, funnel
from src.waste_detection import review


def test_repeatable():
    a, b = generate(), generate()
    for name in a:
        pd.testing.assert_frame_equal(a[name], b[name])


def test_sql():
    db = build()
    d = query(db)
    for path in (ROOT / "sql").glob("*.sql"):
        if path.stem != "schema":
            assert len(query(db, path.stem))
    assert query(db, "channel_roi").revenue.sum() == pytest.approx(d.revenue.sum())
    assert d.revenue.sum() * 100 == pytest.approx(
        db.execute("select sum(amount_cents) from orders").fetchone()[0]
    )
    assert (
        d.acquired.sum() == db.execute("select count(*) from customers").fetchone()[0]
    )
    assert (d.conversions == d.purchases).all()
    assert (funnel(d).lost.dropna() >= 0).all()
    db.execute("update daily_performance set conversions=0")
    with pytest.raises(ValueError):
        validate(db)


def test_metrics():
    d = pd.DataFrame(
        dict(
            campaign=["x"],
            spend=[100],
            revenue=[200],
            clicks=[20],
            impressions=[1000],
            leads=[10],
            conversions=[5],
            acquired=[2],
        )
    )
    t = report(d)
    assert t.loc[
        0,
        [
            "CTR",
            "CPC",
            "CPM",
            "CVR",
            "CPL",
            "CPA",
            "CAC",
            "ROAS",
            "ROI",
            "contribution",
        ],
    ].astype(float).tolist() == pytest.approx(
        [0.02, 5, 100, 0.25, 10, 20, 50, 2, -0.2, -20]
    )
    assert review(t).status.iloc[0] == "Insufficient evidence"
    assert review(t, 50, 10).status.iloc[0] == "Investigate"
    assert report(d.iloc[:0]).empty
    d.iloc[:, 1:] = 0
    assert report(d)[["CAC", "CPA", "CTR", "ROAS"]].isna().all().all()
    with pytest.raises(ValueError):
        report(d, margin=2)

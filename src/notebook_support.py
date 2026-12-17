"""Shared notebook setup and reconciliation with the Streamlit data path."""

import sqlite3

import numpy as np
import pandas as pd
from IPython.display import Markdown, display

from .config import DB
from .database import build, query
from .data_validation import validate
from .metrics import report


def note(message):
    display(Markdown(message))


def snapshot():
    app = build()
    db = app
    if DB.is_file():
        db = sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)
        validate(db)
        keys = ["day", "campaign_id"]

        def for_check(conn):
            return query(conn).sort_values(keys).reset_index(drop=True)

        pd.testing.assert_frame_equal(for_check(db), for_check(app), check_exact=True)
        app.close()
    daily = query(db)
    totals = report(daily.assign(scope="all"), "scope").iloc[0]
    ledger = db.execute("""
        SELECT (SELECT sum(spend_cents) FROM daily_performance)/100.0,
               sum(amount_cents)/100.0, count(*), count(distinct customer_id)
        FROM orders
    """).fetchone()
    np.testing.assert_allclose(
        totals[["spend", "revenue", "conversions", "acquired"]].to_numpy(float),
        ledger,
        rtol=0,
        atol=1e-7,
    )
    return db, daily

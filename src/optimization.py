"""Solve separable concave allocation by marginal equalization."""

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from .config import CHANNELS


def defaults():
    return pd.DataFrame(
        dict(
            channel=CHANNELS,
            eligible=True,
            minimum=2000,
            maximum=[50000, 35000, 45000, 35000, 25000],
            a=[1450, 510, 1120, 940, 850],
            k=[18000, 13000, 15000, 13000, 3400],
            value=[124, 90, 108, 78, 97],
        )
    )


def solve(p, budget=100000, margin=0.4, objective="contribution"):
    if (
        objective not in ("contribution", "conversions")
        or not 0 <= margin <= 1
        or not np.isfinite(budget)
        or budget <= 0
        or budget > 1e9
        or round(budget, 2) != budget
    ):
        raise ValueError(
            "Choose a valid objective, margin and positive budget up to SGD 1 billion in cents or dollars."
        )
    if (
        p.empty
        or p.channel.duplicated().any()
        or p.isna().any().any()
        or not pd.api.types.is_bool_dtype(p.eligible)
    ):
        raise ValueError("Provide complete, unique channel rows and eligibility.")
    lo, hi, a, k, v = p[["minimum", "maximum", "a", "k", "value"]].to_numpy(float).T
    if (
        not np.isfinite([lo, hi, a, k, v]).all()
        or (lo < 0).any()
        or (hi < lo).any()
        or (hi > 1e9).any()
        or np.min([a, k, v]) <= 0
        or not np.array_equal(np.round([lo, hi], 2), [lo, hi])
    ):
        raise ValueError(
            "Check allocation bounds, cent precision and positive response parameters."
        )
    lo, hi = [
        np.rint(x * p.eligible.to_numpy() * 100).astype(np.int64) for x in (lo, hi)
    ]
    total = round(budget * 100)
    if not lo.sum() <= total <= hi.sum():
        raise ValueError(
            f"Eligible limits allow SGD {lo.sum() / 100:,.2f} to {hi.sum() / 100:,.2f}. Adjust budget or limits."
        )
    # With fixed spend the cost term is constant. At zero margin every split ties.
    weight = a * v if objective == "contribution" and margin else a

    def allocation(price):
        return np.clip((weight / price - k) * 100, lo, hi)

    if total == lo.sum():
        cents = lo.copy()
    elif total == hi.sum():
        cents = hi.copy()
    else:
        price = brentq(
            lambda x: allocation(x).sum() - total,
            np.min(weight / (k + hi / 100)) * 0.5,
            np.max(weight / k) * 2,
            xtol=1e-300,
        )
        cents = np.floor(allocation(price)).astype(np.int64)
        for _ in range(int(total - cents.sum())):
            gain = weight * np.log1p(0.01 / (k + cents / 100))
            cents[np.argmax(np.where(cents < hi, gain, -np.inf))] += 1
    if cents.sum() != total or (cents < lo).any() or (cents > hi).any():
        raise ArithmeticError("Allocation precision failure")
    return cents / 100

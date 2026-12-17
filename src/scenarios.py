import numpy as np
import pandas as pd
from .optimization import solve


def compare(p, history, budget=100000, margin=0.4, objective="contribution"):
    best = solve(p, budget, margin, objective)
    h = (
        history.groupby("channel")
        .spend.sum()
        .reindex(p.channel, fill_value=0)
        .to_numpy()
    )
    if h.sum() <= 0:
        raise ValueError("Historical spend required")
    rows = []
    for name, b in [
        ("Historical mix", budget * h / h.sum()),
        ("Equal", np.full(len(p), budget / len(p))),
        ("Optimized", best),
    ]:
        volume = p.a * np.log1p(b / p.k)
        revenue = volume * p.value
        cap = p.maximum * p.eligible
        floor = p.minimum * p.eligible
        rows.append(
            pd.DataFrame(
                dict(
                    scenario=name,
                    channel=p.channel,
                    spend=b,
                    conversions=volume,
                    revenue=revenue,
                    contribution=margin * revenue - b,
                    headroom=cap - b,
                    above_floor=b - floor,
                    feasible=(b >= floor) & (b <= cap),
                )
            )
        )
    detail = pd.concat(rows, ignore_index=True)
    group = detail.groupby("scenario", sort=False)
    totals = group[["spend", "conversions", "revenue", "contribution"]].sum()
    totals["ROAS"] = totals.revenue / budget
    totals["CPA"] = budget / totals.conversions
    totals["within_limits"] = group.feasible.all()
    totals["change_vs_history"] = totals[objective] - totals[objective].iloc[0]
    return totals.reset_index(), detail

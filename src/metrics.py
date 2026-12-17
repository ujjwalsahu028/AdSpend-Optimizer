import pandas as pd
import numpy as np

BASE = ["spend", "revenue", "impressions", "clicks", "leads", "conversions", "acquired"]


def report(data, key="campaign", margin=0.4):
    if not 0 <= margin <= 1:
        raise ValueError("Invalid margin")
    t = data.groupby(key)[BASE].sum()
    t["contribution"] = margin * t.revenue - t.spend
    for label, a, b in [
        ("CTR", "clicks", "impressions"),
        ("CPC", "spend", "clicks"),
        ("CPM", "spend", "impressions"),
        ("CVR", "conversions", "clicks"),
        ("CPL", "spend", "leads"),
        ("CPA", "spend", "conversions"),
        ("CAC", "spend", "acquired"),
        ("ROAS", "revenue", "spend"),
        ("ROI", "contribution", "spend"),
    ]:
        t[label] = t[a] / t[b].replace(0, np.nan) * (1000 if label == "CPM" else 1)
    t["repeat_orders"] = t.conversions - t.acquired
    t["rank"] = t.ROAS.rank(ascending=False, method="dense")
    return t.sort_values("rank").reset_index()


def funnel(data):
    counts = data[BASE[2:6]].sum()
    return (
        pd.DataFrame(
            {
                "volume": counts,
                "lost": counts.shift() - counts,
                "retention": counts / counts.shift().replace(0, np.nan),
            }
        )
        .rename_axis("stage")
        .reset_index()
    )

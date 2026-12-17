"""Generate integer-cent ledgers in chronological order."""

import numpy as np
import pandas as pd
from .config import SEED, CHANNELS


def generate(seed=SEED):
    r = np.random.default_rng(seed)
    n = 75
    ids = np.arange(n)
    ch = ids % 5
    channels = pd.DataFrame(dict(channel_id=range(5), channel=CHANNELS))
    start = r.integers(0, 100, n)
    end = r.integers(260, 365, n)
    start[:10] = 0
    end[:10] = 364
    dates = pd.date_range("2025-01-01", periods=365).strftime("%Y-%m-%d").to_numpy()
    caps = r.integers(3500, 10500, n)
    campaigns = pd.DataFrame(
        dict(
            campaign_id=ids,
            channel_id=ch,
            campaign=[f"{CHANNELS[c]} / {i:02}" for i, c in enumerate(ch)],
            start_date=dates[start],
            end_date=dates[end],
            daily_cap_cents=caps,
            region=r.choice(["Central", "East", "West", "North", "North-East"], n),
            device=r.choice(["Mobile", "Desktop", "Tablet"], n, p=[0.62, 0.3, 0.08]),
            segment=r.choice(["Value", "Core", "Premium"], n),
        )
    )
    day, i = np.where(
        (np.arange(365)[:, None] >= start) & (np.arange(365)[:, None] <= end)
    )
    c = ch[i]

    def by(values):
        return np.array(values)[c]

    demand = (
        1
        + 0.09 * np.sin(day / 365 * 2 * np.pi)
        + 0.32 * (day >= 304)
        + 0.1 * ((day + 2) % 7 >= 5)
    )
    spend = np.minimum(
        caps[i], np.rint(caps[i] * r.uniform(0.48, 0.96, len(i)) * demand)
    ).astype(int)
    cpc = by([145, 55, 85, 68, 24]) * r.lognormal(0, 0.16, len(i))
    clicks = r.poisson(spend / cpc)
    impressions = clicks + r.poisson(
        spend / cpc * (1 / by([0.054, 0.009, 0.023, 0.017, 0.075]) - 1)
    )
    leads = r.binomial(clicks, by([0.28, 0.11, 0.19, 0.16, 0.31]))
    quality = r.uniform(0.32, 1.52, n)[i]
    saturation = np.log1p(spend / 5000) / (spend / 5000)
    conversions = r.binomial(
        leads,
        np.minimum(
            0.95, quality * demand * saturation * by([0.21, 0.095, 0.16, 0.15, 0.24])
        ),
    )
    daily = pd.DataFrame(
        dict(
            day=dates[day],
            campaign_id=i,
            spend_cents=spend,
            impressions=impressions,
            clicks=clicks,
            leads=leads,
            conversions=conversions,
        )
    )
    row = np.repeat(np.arange(len(i)), conversions)
    new = r.random(len(row)) < by([0.76, 0.65, 0.6, 0.7, 0.12])[row]
    new[:1] = True
    count = new.cumsum()
    customer = np.where(new, count, 1 + (r.random(len(row)) * count).astype(int))
    customers = pd.DataFrame(
        dict(customer_id=count[new], first_order_id=np.flatnonzero(new) + 1)
    )
    price = campaigns.segment.map(
        {"Value": 6500, "Core": 10500, "Premium": 17500}
    ).to_numpy()[i[row]]
    orders = pd.DataFrame(
        dict(
            order_id=np.arange(len(row)) + 1,
            customer_id=customer,
            day=dates[day[row]],
            campaign_id=i[row],
            amount_cents=np.maximum(
                1, np.rint(price * r.lognormal(0, 0.32, len(row))).astype(int)
            ),
        )
    )
    return dict(
        channels=channels,
        campaigns=campaigns,
        daily_performance=daily,
        customers=customers,
        orders=orders,
    )

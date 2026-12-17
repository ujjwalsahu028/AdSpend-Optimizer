import numpy as np


def review(t, minimum=1000, sample=500, rate=0.02):
    if minimum < 0 or sample < 1 or not 0 <= rate <= 1:
        raise ValueError("Invalid review threshold")
    loss = t.contribution < 0
    thin = (t.clicks < sample) | (t.spend < minimum)
    return t.assign(
        historical_loss=loss,
        status=np.select(
            [thin, loss | (t.CVR < rate)],
            ["Insufficient evidence", "Investigate"],
            default="Monitor",
        ),
    ).sort_values("contribution")

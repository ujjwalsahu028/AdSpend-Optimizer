import numpy as np
import pytest
from src.optimization import defaults, solve
from src.scenarios import compare


@pytest.mark.parametrize("objective", ["conversions", "contribution"])
def test_optimum(objective):
    p = defaults().iloc[:2].copy()
    p.minimum = 0
    p.maximum = 100
    b = solve(p, 100, 0.4, objective)
    x = np.arange(10001) / 100
    grid = np.column_stack([x, 100 - x])
    w = (p.a * p.value if objective == "contribution" else p.a).to_numpy()

    def score(m):
        return np.log1p(m / p.k.to_numpy()) @ w

    assert score(b) == pytest.approx(score(grid).max())
    assert np.array_equal(b, solve(p, 100, 0.4, objective))


def test_limits():
    p = defaults()
    p.loc[1, "eligible"] = False
    for budget in [8000, 8000.01, 100000, 155000]:
        b = solve(p, budget)
        assert b.sum() == pytest.approx(budget) and b[1] == 0
        assert (b >= p.minimum * p.eligible).all() and (b <= p.maximum).all()
    for budget in [-1, 0, 7999, 155001, np.nan]:
        with pytest.raises(ValueError):
            solve(p, budget)
    p.loc[0, "k"] = 0
    with pytest.raises(ValueError):
        solve(p)


def test_scenarios():
    p = defaults()
    p.maximum = 50000
    h = p.assign(spend=[10, 12, 15, 13, 8])
    for obj in ["contribution", "conversions"]:
        t, d = compare(p, h, objective=obj)
        assert t.within_limits.all()
        assert t[obj].iloc[-1] >= t[obj].max() - 1e-7
        assert np.allclose(d.contribution, d.revenue * 0.4 - d.spend)
    assert not np.array_equal(solve(p), solve(p, objective="conversions"))

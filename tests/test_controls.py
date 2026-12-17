from streamlit.testing.v1 import AppTest
from src.optimization import defaults, solve
import numpy as np
import pytest


def test_plan_controls():
    app = AppTest.from_file("app.py", default_timeout=90).run()
    app.radio[0].set_value("Budget Optimizer").run()
    app.number_input[0].set_value(1).run()
    assert not app.exception and "Eligible limits" in app.warning[0].value
    app.number_input[0].set_value(100000).run()
    app.selectbox[0].set_value("conversions").run()
    assert not app.exception and len(app.metric) == 4
    app.radio[0].set_value("Scenario Comparison").run()
    app.selectbox[1].set_value("Email").run()
    assert not app.exception and len(app.dataframe) >= 3


def test_random_feasible_plans():
    rng = np.random.default_rng(42)
    for _ in range(40):
        p = defaults()
        p.minimum = rng.integers(0, 5000, len(p))
        p.maximum = p.minimum + rng.integers(1, 40000, len(p))
        budget = rng.integers(p.minimum.sum() * 100, p.maximum.sum() * 100) / 100
        b = solve(p, budget)
        assert round(b.sum() * 100) == round(budget * 100)
        assert (b >= p.minimum).all() and (b <= p.maximum).all()
        weight = (p.a * p.value).to_numpy()
        add = weight * np.log1p(0.01 / (p.k.to_numpy() + b))
        remove = -weight * np.log1p(-0.01 / (p.k.to_numpy() + b))
        assert add[b < p.maximum].max() <= remove[b > p.minimum].min() + 1e-10


def test_invalid_inputs():
    for args in [{"objective": "revenue"}, {"margin": -1}, {"budget": 10000.001}]:
        with pytest.raises(ValueError):
            solve(defaults(), **args)

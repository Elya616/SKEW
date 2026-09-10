import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.simulator import (
    generate_market_events,
    run_no_trading_baseline,
    run_fixed_spread_market_maker,
    run_inventory_aware_market_maker,
)


def test_market_events_have_expected_columns():
    events = generate_market_events(num_steps=20)

    expected_columns = {
        "step",
        "mid_price",
        "order_side",
        "order_size",
        "volatility",
    }

    assert len(events) == 20
    assert expected_columns.issubset(events.columns)
    assert (events["mid_price"] > 0).all()


def test_no_trading_baseline_has_zero_pnl():
    events = generate_market_events(num_steps=20)
    result = run_no_trading_baseline(events)

    assert (result["inventory"] == 0).all()
    assert (result["cash"] == 0).all()
    assert (result["pnl"] == 0).all()


def test_fixed_spread_market_maker_runs():
    events = generate_market_events(num_steps=20)
    result = run_fixed_spread_market_maker(events)

    assert len(result) == 20
    assert result["filled"].all()
    assert np.isfinite(result["pnl"]).all()


def test_inventory_aware_market_maker_runs():
    events = generate_market_events(num_steps=20)
    result = run_inventory_aware_market_maker(events)

    assert len(result) == 20
    assert "inventory" in result.columns
    assert "pnl" in result.columns
    assert np.isfinite(result["pnl"]).all()

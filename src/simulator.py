import numpy as np
import pandas as pd


def generate_market_events(
    num_steps=100,
    initial_price=100.0,
    volatility=0.15,
    buy_probability=0.5,
    seed=42
):
    """
    Generate synthetic market events with configurable
    buy-side order-flow pressure.
    """

    if not 0.0 <= buy_probability <= 1.0:
        raise ValueError("buy_probability must be between 0 and 1")

    rng = np.random.default_rng(seed)
    mid_price = initial_price
    records = []

    for step in range(num_steps):
        price_change = rng.normal(0, volatility)
        mid_price = max(0.01, mid_price + price_change)

        order_side = rng.choice(
            ["sell", "buy"],
            p=[1 - buy_probability, buy_probability]
        )

        order_size = int(rng.integers(1, 4))

        records.append({
            "step": step,
            "mid_price": round(mid_price, 4),
            "order_side": order_side,
            "order_size": order_size,
            "volatility": volatility,
            "buy_probability": buy_probability,
        })

    return pd.DataFrame(records)


def run_no_trading_baseline(market_events):
    result = market_events.copy()

    result["bid_price"] = np.nan
    result["ask_price"] = np.nan
    result["filled"] = False
    result["inventory"] = 0
    result["cash"] = 0.0
    result["pnl"] = 0.0

    return result


def run_fixed_spread_market_maker(
    market_events,
    spread=0.20
):
    result = market_events.copy()

    inventory = 0
    cash = 0.0
    records = []

    for _, event in market_events.iterrows():
        mid_price = event["mid_price"]
        order_side = event["order_side"]
        order_size = event["order_size"]

        bid_price = mid_price - spread / 2
        ask_price = mid_price + spread / 2

        filled = True

        if order_side == "buy":
            cash += ask_price * order_size
            inventory -= order_size
        else:
            cash -= bid_price * order_size
            inventory += order_size

        pnl = cash + inventory * mid_price

        records.append({
            "bid_price": bid_price,
            "ask_price": ask_price,
            "filled": filled,
            "inventory": inventory,
            "cash": cash,
            "pnl": pnl
        })

    strategy_result = pd.DataFrame(records)
    return pd.concat(
        [result.reset_index(drop=True), strategy_result],
        axis=1
    )


def run_inventory_aware_market_maker(
    market_events,
    base_spread=0.20,
    inventory_penalty=0.03,
    max_inventory=10
):
    result = market_events.copy()

    inventory = 0
    cash = 0.0
    records = []

    for _, event in market_events.iterrows():
        mid_price = event["mid_price"]
        order_side = event["order_side"]
        order_size = event["order_size"]

        reservation_price = (
            mid_price - inventory_penalty * inventory
        )

        bid_price = reservation_price - base_spread / 2
        ask_price = reservation_price + base_spread / 2

        filled = False

        if order_side == "buy" and inventory > -max_inventory:
            cash += ask_price * order_size
            inventory -= order_size
            filled = True

        elif order_side == "sell" and inventory < max_inventory:
            cash -= bid_price * order_size
            inventory += order_size
            filled = True

        pnl = cash + inventory * mid_price

        records.append({
            "bid_price": bid_price,
            "ask_price": ask_price,
            "filled": filled,
            "inventory": inventory,
            "cash": cash,
            "pnl": pnl
        })

    strategy_result = pd.DataFrame(records)
    return pd.concat(
        [result.reset_index(drop=True), strategy_result],
        axis=1
    )


def calculate_metrics(result, horizon=5):
    pnl = result["pnl"]
    inventory = result["inventory"]

    running_max = pnl.cummax()
    drawdown = pnl - running_max

    future_mid_price = result["mid_price"].shift(-horizon)

    trade_price = np.where(
        result["order_side"] == "buy",
        result["ask_price"],
        result["bid_price"],
    )

    adverse_selection = np.where(
        (result["order_side"] == "buy")
        & (future_mid_price > trade_price),
        future_mid_price - trade_price,
        np.where(
            (result["order_side"] == "sell")
            & (future_mid_price < trade_price),
            trade_price - future_mid_price,
            0.0,
        ),
    )

    valid_observations = (
        result["filled"]
        & future_mid_price.notna()
    )

    if valid_observations.any():
        average_adverse_selection = float(
            np.mean(adverse_selection[valid_observations])
        )
    else:
        average_adverse_selection = 0.0

    return {
        "final_pnl": pnl.iloc[-1],
        "maximum_drawdown": drawdown.min(),
        "inventory_volatility": inventory.std(),
        "maximum_inventory": inventory.abs().max(),
        "fill_rate": result["filled"].mean(),
        "average_adverse_selection": average_adverse_selection,
    }
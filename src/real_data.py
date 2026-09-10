from pathlib import Path

import pandas as pd
import requests


BINANCE_AGG_TRADES_URL = (
    "https://api.binance.com/api/v3/aggTrades"
)


def fetch_binance_trades(
    symbol="BTCUSDT",
    start_time_ms=None,
    end_time_ms=None,
    limit=500,
):
    """
    Download public aggregate trades from Binance.

    m=True means the buyer was the maker, so the
    seller was the aggressive side.
    """

    params = {
        "symbol": symbol,
        "limit": limit,
    }

    if start_time_ms is not None:
        params["startTime"] = start_time_ms

    if end_time_ms is not None:
        params["endTime"] = end_time_ms

    response = requests.get(
        BINANCE_AGG_TRADES_URL,
        params=params,
        timeout=20,
    )

    response.raise_for_status()
    data = response.json()

    if not data:
        raise ValueError("No trade data was returned.")

    records = []

    for trade in data:
        trade_price = float(trade["p"])

        records.append({
            "trade_id": int(trade["a"]),
            "timestamp": int(trade["T"]),
            "trade_price": trade_price,

            # The simulator currently expects mid_price.
            # Here, trade_price is used as a proxy.
            "mid_price": trade_price,

            "order_size": float(trade["q"]),

            # m=True: buyer is maker, seller is aggressive.
            "order_side": (
                "sell" if trade["m"] else "buy"
            ),
        })

    result = pd.DataFrame(records)
    result["step"] = range(len(result))

    return result


def save_real_market_events(
    symbol="BTCUSDT",
    limit=500,
):
    data = fetch_binance_trades(
        symbol=symbol,
        limit=limit,
    )

    project_root = Path(__file__).resolve().parents[1]
    output_path = (
        project_root
        / "data"
        / f"{symbol.lower()}_real_trades.csv"
    )

    data.to_csv(output_path, index=False)

    print(f"Downloaded {len(data)} trades.")
    print(f"Saved data to: {output_path}")
    print("\nFirst five rows:")
    print(data.head().to_string(index=False))


if __name__ == "__main__":
    save_real_market_events()
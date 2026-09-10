from pathlib import Path

import pandas as pd

from simulator import (
    calculate_metrics,
    run_fixed_spread_market_maker,
    run_inventory_aware_market_maker,
    run_no_trading_baseline,
)


def main():
    project_root = Path(__file__).resolve().parents[1]

    data_path = (
        project_root
        / "data"
        / "btcusdt_real_trades.csv"
    )

    results_path = (
        project_root
        / "data"
        / "real_strategy_results.csv"
    )

    market_events = pd.read_csv(data_path)

    strategies = {
        "no_trading": run_no_trading_baseline(
            market_events
        ),
        "fixed_spread": run_fixed_spread_market_maker(
            market_events,
            spread=2.0,
        ),
        "inventory_aware": run_inventory_aware_market_maker(
            market_events,
            base_spread=2.0,
            inventory_penalty=5.0,
            max_inventory=0.5,
        ),
    }

    records = []

    for strategy_name, result in strategies.items():
        metrics = calculate_metrics(result)

        records.append({
            "strategy": strategy_name,
            **metrics,
        })

    results = pd.DataFrame(records)
    results.to_csv(results_path, index=False)

    print("Real-data experiment completed.")
    print(f"Saved results to: {results_path}")
    print("\nStrategy comparison:")
    print(results.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
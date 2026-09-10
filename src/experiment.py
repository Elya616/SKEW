from pathlib import Path

import pandas as pd

from simulator import (
    calculate_metrics,
    generate_market_events,
    run_fixed_spread_market_maker,
    run_inventory_aware_market_maker,
    run_no_trading_baseline,
)


def main():
    scenarios = {
        "balanced": 0.50,
        "buy_pressure": 0.70,
        "sell_pressure": 0.30,
    }

    experiment_results = []

    for scenario_name, buy_probability in scenarios.items():
        for seed in range(50):
            market_events = generate_market_events(
                num_steps=500,
                buy_probability=buy_probability,
                seed=seed,
            )

            strategies = {
                "no_trading": run_no_trading_baseline(market_events),
                "fixed_spread": run_fixed_spread_market_maker(
                    market_events
                ),
                "inventory_aware": run_inventory_aware_market_maker(
                    market_events
                ),
            }

            for strategy_name, result in strategies.items():
                metrics = calculate_metrics(result)

                experiment_results.append({
                    "scenario": scenario_name,
                    "buy_probability": buy_probability,
                    "seed": seed,
                    "strategy": strategy_name,
                    **metrics,
                })

    results = pd.DataFrame(experiment_results)

    project_root = Path(__file__).resolve().parents[1]
    output_path = project_root / "data" / "imbalance_experiment_results.csv"

    results.to_csv(output_path, index=False)

    summary = (
        results
        .groupby(["scenario", "strategy"])
        .mean(numeric_only=True)
        .round(4)
    )

    print("Order-flow imbalance experiment completed.")
    print(f"Saved results to: {output_path}")
    print("\nAverage metrics by scenario and strategy:")
    print(summary)


if __name__ == "__main__":
    main()
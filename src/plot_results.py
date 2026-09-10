from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def main():
    project_root = Path(__file__).resolve().parents[1]

    results_path = (
        project_root
        / "data"
        / "imbalance_experiment_results.csv"
    )

    figures_path = (
        project_root
        / "figures"
        / "imbalance_comparison.png"
    )

    results = pd.read_csv(results_path)

    summary = (
        results
        .groupby(["scenario", "strategy"])
        .mean(numeric_only=True)
        .reset_index()
    )

    scenario_order = [
        "balanced",
        "buy_pressure",
        "sell_pressure",
    ]

    strategy_order = [
        "fixed_spread",
        "inventory_aware",
        "no_trading",
    ]

    metrics = [
        ("final_pnl", "Average Final P&L"),
        ("maximum_drawdown", "Average Maximum Drawdown"),
        ("inventory_volatility", "Inventory Volatility"),
        ("maximum_inventory", "Maximum Inventory"),
    ]

    colors = {
        "fixed_spread": "#377eb8",
        "inventory_aware": "#e41a1c",
        "no_trading": "#999999",
    }

    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    axes = axes.flatten()

    for axis, (metric, title) in zip(axes, metrics):
        for strategy in strategy_order:
            strategy_data = summary[
                summary["strategy"] == strategy
            ].set_index("scenario").reindex(scenario_order)

            axis.plot(
                scenario_order,
                strategy_data[metric],
                marker="o",
                linewidth=2,
                label=strategy,
                color=colors[strategy],
            )

        axis.set_title(title)
        axis.set_xlabel("Market Scenario")
        axis.set_ylabel(metric)
        axis.grid(alpha=0.3)
        axis.tick_params(axis="x", rotation=20)

    axes[0].legend()

    fig.suptitle(
        "Strategy Performance Under Order-Flow Imbalance",
        fontsize=16,
        fontweight="bold",
    )

    plt.tight_layout()
    plt.savefig(figures_path, dpi=300)
    print(f"Saved figure to: {figures_path}")


if __name__ == "__main__":
    main()
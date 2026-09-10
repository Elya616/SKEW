Inventory-Aware Market Making Under Order-Flow Imbalance

Case Analysis

1. Research Question

A market maker earns the bid-ask spread by continuously posting bid and ask quotes.

The main risk is that the market maker does not control the direction of incoming orders. When orders repeatedly arrive from one side, the market maker can accumulate a large directional inventory position.

That inventory exposes the market maker to future price movements. A strategy may therefore achieve a high final P&L while still experiencing large drawdowns and substantial inventory risk.

This analysis focuses on two questions:

* Can inventory-aware quoting reduce inventory exposure under one-sided order flow?
* What does the strategy sacrifice in exchange for this risk reduction?

The trade-offs considered in this analysis are:

* Final P&L
* Maximum drawdown
* Inventory volatility
* Maximum inventory
* Fill rate
* Adverse selection

2. Strategy Design

2.1 No-trading baseline

The no-trading strategy does not provide quotes or execute trades.

It is not intended to be a practical market-making strategy. It provides a reference point for measuring the consequences of actively providing liquidity.

Expected behaviour:

* Final P&L remains zero;
* Inventory remains zero;
* Fill rate remains zero;
* No inventory risk is taken.

2.2 Fixed-spread strategy

The fixed-spread strategy continuously posts symmetric quotes around the mid-price:

Bid_t = Mid_t - s / 2

Ask_t = Mid_t + s / 2

The strategy remains active regardless of its current inventory.

Its main advantage is high execution activity. Its main weakness is that it does not react when order flow becomes persistently one-sided.

2.3 Inventory-aware strategy

The inventory-aware strategy adjusts its reservation price according to its current inventory:

R_t = Mid_t - gamma × Inventory_t

The parameter gamma controls the strength of the inventory penalty.

The strategy also rejects trades that would push its inventory beyond the permitted range.

The purpose of this adjustment is not to predict the next price movement. The purpose is to reduce the probability that the market maker continues accumulating a position in the same direction.

3. Synthetic Experimental Setup

Each synthetic simulation contains 500 market events.

Each event includes:

* A mid-price;
* An order direction;
* An order size;
* A volatility parameter;
* A buy-order probability.

Order-flow imbalance is controlled through the probability of a buy order:

Scenario: Balanced

* Buy-order probability: 0.50
* Buy and sell orders are approximately balanced.

Scenario: Buy pressure

* Buy-order probability: 0.70
* Buy orders arrive more frequently.

Scenario: Sell pressure

* Buy-order probability: 0.30
* Sell orders arrive more frequently.

Each scenario is repeated across 50 random seeds.

The reported synthetic results are averages across these 50 simulated paths. Using multiple seeds reduces the chance that the conclusion depends on one particular random price path.

4. Evaluation Metrics

Final P&L is calculated as:

P&L_t = Cash_t + Inventory_t × Mid_t

This combines realised trading cash with the mark-to-market value of the remaining inventory.

Maximum drawdown measures the largest decline from the highest P&L reached during the simulation.

Inventory volatility measures how strongly the inventory position changes over time.

Maximum inventory records the largest absolute inventory position reached.

Fill rate measures the proportion of market orders accepted by the strategy.

Adverse selection measures an unfavourable price movement after an executed trade.

Examples include:

* The market maker sells, and the price subsequently rises;
* The market maker buys, and the price subsequently falls.

5. Synthetic Results

5.1 Balanced order flow

Fixed-spread strategy:

* Final P&L: 69.87
* Maximum drawdown: -111.81
* Inventory volatility: 18.88
* Maximum inventory: 60.92
* Fill rate: 1.00
* Adverse selection: 0.09

Inventory-aware strategy:

* Final P&L: 57.78
* Maximum drawdown: -14.63
* Inventory volatility: 6.40
* Maximum inventory: 12.00
* Fill rate: 0.90
* Adverse selection: 0.12

The fixed-spread strategy earns 12.09 more units of final P&L than the inventory-aware strategy.

However, the difference in risk is much larger than the difference in P&L:

* Maximum drawdown magnitude decreases by approximately 86.9%;
* Inventory volatility decreases by approximately 66.1%;
* Maximum inventory decreases from 60.92 to 12.00.

Even when order flow is balanced, the fixed-spread strategy earns its additional P&L while carrying much greater inventory exposure.

5.2 Buy pressure

Fixed-spread strategy:

* Final P&L: 195.20
* Maximum drawdown: -866.50
* Inventory volatility: 113.69
* Maximum inventory: 393.34
* Fill rate: 1.00
* Adverse selection: 0.09

Inventory-aware strategy:

* Final P&L: 42.22
* Maximum drawdown: -26.29
* Inventory volatility: 2.85
* Maximum inventory: 12.00
* Fill rate: 0.62
* Adverse selection: 0.14

The fixed-spread strategy produces a very high final P&L of 195.20. This result is misleading if considered without the risk measures.

The same strategy reaches:

* A maximum drawdown of -866.50;
* A maximum inventory of 393.34;
* Inventory volatility of 113.69.

The inventory-aware strategy accepts fewer trades, reducing its fill rate to 0.62. In exchange, it keeps maximum inventory at 12.00 and maximum drawdown at -26.29.

The buy-pressure scenario shows that a higher final P&L may be caused by taking a very large directional position rather than by generating stable spread income.

5.3 Sell pressure

Fixed-spread strategy:

* Final P&L: -24.43
* Maximum drawdown: -973.19
* Inventory volatility: 116.55
* Maximum inventory: 407.54
* Fill rate: 1.00
* Adverse selection: 0.09

Inventory-aware strategy:

* Final P&L: 38.16
* Maximum drawdown: -27.71
* Inventory volatility: 2.79
* Maximum inventory: 12.00
* Fill rate: 0.60
* Adverse selection: 0.14

Sell pressure produces the clearest failure of the fixed-spread strategy.

Its final P&L becomes negative, while:

* Maximum drawdown reaches -973.19;
* Maximum inventory reaches 407.54;
* Inventory volatility reaches 116.55.

The inventory-aware strategy remains profitable with a final P&L of 38.16.

Compared with the fixed-spread strategy, it reduces:

* Maximum drawdown magnitude by approximately 97.2%;
* Inventory volatility by approximately 97.6%;
* Maximum inventory by approximately 97.1%.

6. Why Adverse Selection Increases Under Pressure

The adverse-selection cost of the inventory-aware strategy increases from approximately 0.12 in the balanced scenario to approximately 0.14 under both buy pressure and sell pressure.

This happens at the same time that the fill rate decreases:

* Balanced: approximately 0.90;
* Buy pressure: 0.62;
* Sell pressure: 0.60.

The inventory-aware strategy is therefore not executing the same set of trades in all scenarios.

Under buy pressure:

* Buy orders cause the market maker to sell;
* Selling reduces the market maker’s inventory;
* Once the market maker becomes sufficiently short, additional trades may be rejected.

Under sell pressure:

* Sell orders cause the market maker to buy;
* Buying increases the market maker’s inventory;
* Once inventory becomes too large, additional trades may be rejected.

This inventory filter changes the composition of executed trades.

The adverse-selection measure is calculated only on accepted trades. Because the strategy rejects some orders and accepts others based on inventory, the remaining executed trades form a selectively chosen sample.

This can increase the average adverse-selection value even though total inventory risk decreases.

There is an important limitation to this explanation.

The current simulator uses a random-walk price process that is independent of order flow. Therefore, the increase from 0.12 to 0.14 should not automatically be interpreted as evidence that rejected orders contain information about future prices.

A more cautious interpretation is:

* Inventory-based filtering changes which trades are executed;
* The accepted trades may have a different average markout;
* This difference may be caused by sample selection rather than predictive information.

A useful future diagnostic would record:

* Whether each order was accepted or rejected;
* Inventory before the order;
* Order direction;
* Execution price;
* Future mid-price after the trade;
* Markout at 1, 5, and 10 event horizons.

The analysis could then compare the future price paths of accepted and rejected orders.

If accepted and rejected orders have similar future price movements, the higher adverse-selection value is mainly a sample-selection effect.

If they have systematically different markouts, the execution rule may be interacting with a genuine relationship between order direction and future price movement.

7. Multi-Window Real-Data Check

A short real-data experiment used 500 BTCUSDT aggregate trades in each of five non-overlapping windows.

The windows were separated by approximately 10 minutes.

The window-level results were:

Window 1

* Buy ratio: 0.902
* Fixed-spread P&L: -114.30
* Inventory-aware P&L: -33.67
* Fixed-spread drawdown: -114.50
* Inventory-aware drawdown: -34.33

Window 2

* Buy ratio: 0.378
* Fixed-spread P&L: 1016.65
* Inventory-aware P&L: -27.78
* Fixed-spread drawdown: -535.03
* Inventory-aware drawdown: -28.86

Window 3

* Buy ratio: 0.754
* Fixed-spread P&L: -55.91
* Inventory-aware P&L: -41.14
* Fixed-spread drawdown: -76.60
* Inventory-aware drawdown: -41.54

Window 4

* Buy ratio: 0.662
* Fixed-spread P&L: -31.81
* Inventory-aware P&L: -16.35
* Fixed-spread drawdown: -41.12
* Inventory-aware drawdown: -18.59

Window 5

* Buy ratio: 0.116
* Fixed-spread P&L: -194.42
* Inventory-aware P&L: -48.50
* Fixed-spread drawdown: -198.14
* Inventory-aware drawdown: -51.94

The inventory-aware strategy produces a better final P&L in four of the five windows.

The exception is Window 2, where the fixed-spread strategy produces an unusually high final P&L of 1016.65.

This one extreme outcome heavily affects the average:

* Fixed-spread mean P&L: 124.04;
* Inventory-aware mean P&L: -33.49.

The standard deviations tell a different story:

* Fixed-spread P&L standard deviation: 502.90;
* Inventory-aware P&L standard deviation: 12.35.

The fixed-spread strategy therefore has a higher mean partly because of one unusually favourable window, but its outcomes are much less stable.

8. Real-Data Risk Results

The average risk results across the five real-data windows are:

Fixed-spread strategy:

* Average maximum drawdown: -193.08;
* Average inventory volatility: 4.02;
* Average maximum inventory: 11.26;
* Average fill rate: 1.00;
* Average adverse selection: 0.16.

Inventory-aware strategy:

* Average maximum drawdown: -35.05;
* Average inventory volatility: 0.44;
* Average maximum inventory: 0.80;
* Average fill rate: 0.35;
* Average adverse selection: 0.58.

The inventory-aware strategy reduces:

* Average drawdown magnitude by approximately 81.8%;
* Average inventory volatility by approximately 89.2%;
* Average maximum inventory by approximately 92.9%.

These risk improvements appear in all five windows.

In every window, the inventory-aware strategy has:

* Lower maximum drawdown;
* Lower inventory volatility;
* Lower maximum inventory.

The cost is also consistent:

* Lower fill rate;
* Higher adverse selection;
* Lower average final P&L.

This means the real-data experiments provide stronger evidence for a robust risk-control effect than for a profitability advantage.

9. Interpretation of the Real-Data P&L Difference

The most notable divergence from the synthetic results is that the inventory-aware strategy has a negative average real-data P&L.

The fixed-spread strategy has a mean P&L of 124.04, while the inventory-aware strategy has a mean P&L of -33.49.

This result should not be interpreted as proof that inventory-aware quoting is systematically worse.

There are two main reasons.

First, the experiment contains only five windows. These windows are much fewer than the 50 random seeds used in the synthetic experiments.

Second, one fixed-spread outcome is unusually large:

* Fixed-spread P&L in Window 2: 1016.65;
* Inventory-aware P&L in Window 2: -27.78.

That single outcome strongly increases the fixed-spread mean.

The inventory-aware strategy performs better in four of the five windows, even though its average is negative.

The real-data result may also reflect short-term trend behaviour. A strategy that becomes more selective can miss profitable trades during a short directional move.

This behaviour is different from the synthetic random walk, where prices are not directly driven by order-flow imbalance.

The correct conclusion is therefore not that inventory-aware quoting is more profitable.

The more defensible conclusion is:

* Inventory-aware quoting consistently reduces inventory exposure and drawdown;
* It produces more stable P&L across the observed windows;
* It reduces execution activity;
* It may lose profitability during short trending periods;
* Its average adverse-selection cost is higher among executed trades.

10. Statistical Limitations

The synthetic experiments report averages across 50 random seeds.

The real-data experiment reports means and standard deviations across five windows.

The standard deviation is important because it shows how much results vary across market paths.

The fixed-spread strategy has a real-data P&L standard deviation of 502.90, compared with 12.35 for the inventory-aware strategy.

However, five windows are not enough for a strong statistical claim. The windows may also be correlated because they come from the same market and are relatively close in time.

The results should therefore be interpreted descriptively rather than reported as statistically significant.

A stronger analysis would use:

* More non-overlapping real-data windows;
* Paired comparisons using the same market path;
* Confidence intervals;
* Bootstrap intervals;
* A paired t-test for strategy differences.

The current analysis does not claim statistical significance. It uses the observed variation to show that fixed-spread profitability is highly unstable, while inventory-aware risk measures are more consistent.

11. Limitations and Future Work

The simulator uses a simplified price process and execution model.

The current model does not include:

* A full limit order book;
* Queue position;
* Realistic probabilistic fills;
* Order cancellations;
* Transaction fees;
* Execution latency;
* Market impact;
* A price process directly driven by order-flow imbalance.

The real-data experiment also uses executed trade price as a proxy for the mid-price.

The five-window experiment is more informative than the original single-window check, but it is still too small to represent a complete validation of the strategy.

Future work should:

* Add a price process that responds to order-flow imbalance;
* Record accepted and rejected orders separately;
* Compare markouts at multiple horizons;
* Add transaction costs and realistic fill probabilities;
* Use longer historical datasets;
* Test the strategies with full order-book information.

12. Conclusion

The experiments show that market-making performance cannot be evaluated using final P&L alone.

The fixed-spread strategy remains fully active and can generate very high final P&L in favourable windows. However, it is vulnerable to persistent one-sided order flow and can accumulate extremely large directional positions.

The inventory-aware strategy accepts fewer trades. Its average P&L is lower in the real-data experiment, and its adverse-selection cost is higher.

Its main advantage is risk control.

Across all five real-data windows, it produces:

* Lower maximum drawdown;
* Lower inventory volatility;
* Lower maximum inventory;
* More stable final P&L.

The most defensible conclusion is:

Inventory-aware quoting provides robust control of inventory exposure and drawdown, but this protection comes at the cost of lower fill rates, possible profitability losses in short trending windows, and higher adverse-selection costs among executed trades.

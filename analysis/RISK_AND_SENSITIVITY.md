# Risk and sensitivity

The packaged simulations use 500 paired operating years per scenario. In Base, limited outsourcing meets all constraints in **48.2%** of draws, with median service of 94.7% and a 90th-percentile peak backlog of about 1,948. Expansion meets all constraints in **51.6%**, with median service of 95.2% and a 90th-percentile peak backlog of about 2,187. No alternative is feasible in 195 of 500 Base draws (39%). These shares describe the assumed world.

The Low default recommendation, current operations, meets all limits in 32.4% of its draws under assumed operating shocks. Limited outsourcing reaches 97.4% in the Low draws. This justifies preparing a fallback even if current operations is the least-cost plan at the point assumptions. In High, 491 of 500 draws yield no feasible option.

## What changes the choice

- For Base demand, holding other assumptions fixed, the grid changes from current operations at demand multiplier 0.90 to outsourcing at 0.92. At 1.04× outsourcing still qualifies. At 1.06× no option passes. These are observed grid brackets, not exact switch values.
- At 268 weekly 3PL slots, expansion becomes the least-cost feasible option. At 401 slots, outsourcing becomes preferred on the tested grid. A buyer should verify the provider's effective, reliable weekly acceptance capacity.
- In Base, the feasible outsourcing and expansion cash curves cross at **$13.96** per outsourced order. The threshold holds for these capacity, service, launch and budget assumptions. It does not describe High demand.
- In High, week 3 is the latest tested expansion start that meets all targets. It gives 96.57% service and a 1,320-order peak. Week 4 misses service at 94.74%. The week-1 counterfactual gives 98.70% service, 575 peak backlog and $417,506.80 incremental cash. These cases quantify the value of lead time. The existing commissioning assumption is week 10.

The sweep also tests bulky mix, overtime pay, productivity, 3PL price and expansion capital. Review the linked grid for the exact comparison and failed constraints. [Sensitivity grid](../data/scenarios/sensitivity_cases.csv) · [Risk distributions](../data/scenarios/risk_summary.csv).

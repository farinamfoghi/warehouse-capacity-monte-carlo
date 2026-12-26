# BrightDock warehouse capacity under uncertainty
Synthetic / simulated decision-science benchmark. Test whether expansion buys enough reliable capacity to justify its first-year cash premium over outsourcing.

## Decision at a glance

| Evidence | Base scenario |
| --- | ---: |
| Outsourcing incremental cash | $142,561.90 |
| Expansion incremental cash | $366,120.50 |
| Both fail all-constraint feasibility | 204 / 500 |
| Net additional passing years with expansion | 17 / 500 |

**Decision:** advance outsourcing to pilot and contract validation, not automatic commitment. The Base point estimate passes service (97.61%) and backlog (690), but only 48.2% of simulated years pass all three constraints. Expansion's net improvement is 3.4 percentage points, with $223,558.60 more incremental cash at the Base point estimate.

![Base incremental cash by alternative](figures/01_base_cost.png)

![Paired simulation outcomes](figures/02_paired_outcomes.png)

## Why this approach
- Compare plans on the same simulated demand worlds, not unrelated samples.
- Apply service, backlog and incremental cash jointly rather than selecting on throughput alone.
- Use rolling-origin forecast error and demand/price sensitivity to define where the decision changes.

## Data schema
| Source file | Rows | Grain and use |
|---|---:|---|
| `data/processed/active_minutes.csv` | 3 | Stage × order-class median active minutes per order. |
| `data/processed/forecast_rolling_origins.csv` | 400 | Method × rolling training origin × lead; out-of-sample forecast and observed target. |
| `data/processed/forecast_scores.csv` | 4 | One summary row per forecast method; pooled errors across 100 predictions. |
| `data/processed/historical_capacity.csv` | 156 | Week × stage; throughput, mix, effective and labor-only capacity. |
| `data/processed/investment_options.csv` | 12 | Demand scenario × plan; deterministic first-year service, backlog and cash. |
| `data/raw/facility_limits.csv` | 156 | Week × stage; physical capacity ceilings. Blank means not applicable; zero binds. |
| `data/raw/historical_orders_weekly.csv` | 104 | Week × order class; gross release, cancellations, completions and backlog. |
| `data/raw/labor_by_stage_week.csv` | 156 | Week × stage; roster, paid and productive hours and rates. |
| `data/raw/option_inputs.csv` | 11 | Option × resource/unique cost; launch week, added resources and cash inputs. |
| `data/raw/stage_samples.csv` | 450 | Time study observation; active minutes per order and validity. |
| `data/raw/targets.csv` | 3 | Scenario × all three thresholds; backlog cap applies to maximum week-end backlog. |
| `data/raw/weekly_plan.csv` | 312 | Scenario × week × class; net due demand and eligible subset. |
| `data/scenarios/decision_switches.csv` | 11 | Adjacent sensitivity values bracketing changes in the least-cost feasible decision. |
| `data/scenarios/operational_demand.csv` | 312 | Forecast-calibrated scenario × week × class demand. |
| `data/scenarios/price_break_even.csv` | 3 | Scenario × comparison; cost-equivalent provider fee under specified assumptions. |
| `data/scenarios/risk_draws.csv` | 6000 | Scenario × shared simulation draw × option; paired risk results. |
| `data/scenarios/risk_summary.csv` | 12 | Scenario × option; empirical service, backlog and cash quantiles and feasibility. |
| `data/scenarios/sensitivity_cases.csv` | 792 | Scenario × parameter value × option; deterministic feasibility and decision. |
| `data/scenarios/weekly_simulation.csv` | 624 | Scenario × option × week; queue flow, fulfillment, service, cash and stage utilization. |

## Reproduce
1. Install `python -m pip install -r requirements.txt` in an isolated Python 3.12 environment.
2. Open `notebooks/01_decision_analysis.ipynb` and run each cell. It recomputes findings from the frozen source CSVs and creates the four Farinam Lab figures.
3. The included original engine can regenerate the experiments with `python -m src.run_analysis --runs 500` from the repository root. Run that command on a disposable copy because it replaces generated simulation exports.

## Source and limitations
Original public synthetic benchmark archive: [BrightDock data](https://reasonandresult.com/wp-content/uploads/rr-evidence/brightdock/brightdock-capacity-data.zip); SHA256 `e9882f41362c98265cc5d434c233dd8fd2ca379ea6ac19aacd1e0e865b25142f`. Supplied scenario thresholds, labor, outages, demand uncertainty and 3PL assumptions are not observed business outcomes. A provider pilot and timestamped operational evidence are required before real commitment.

## Licensing
Original executable code owned by Farinam Foghi is available under the [MIT license](LICENSE). The owner has designated the original synthetic CSV data under [CC0 1.0](DATA-LICENSE.md). Third-party software, trademarks, external assets and prose are not covered by these grants.

[Interactive case study](https://reasonandresult.com/case-studies/brightdock-warehouse-capacity/) · [Farinam Lab](https://pypi.org/project/farinam-lab/) · [Kaggle dataset](https://www.kaggle.com/datasets/farinamfoghi/warehouse-capacity-monte-carlo) · [Kaggle notebook](https://www.kaggle.com/code/farinamfoghi/brightdock-warehouse-capacity-monte-carlo-risk)

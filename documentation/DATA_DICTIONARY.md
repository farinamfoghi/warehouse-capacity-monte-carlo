# Data dictionary

All dates are local business dates in Indiana. Week starts are Mondays. Counts are whole orders.

| Raw file | Grain | Core fields and interpretation |
|---|---|---|
| `historical_orders_weekly.csv` | Week × order class | Released orders are gross inflow. Canceled orders were canceled within the release week and removed before allocation. Internal and external completions count orders shipped that week. Starting and ending backlog are unfinished net orders. Due-week completions count orders released and completed that week. |
| `labor_by_stage_week.csv` | Week × stage | Scheduled hours are rostered. Regular and overtime hours are paid worked hours. Productive hours are the hours spent on active work. Base and overtime rates are USD per paid hour. |
| `stage_samples.csv` | Time-study observation | Sample ID, order class, stage, observation date, active minutes per order and validity flag. A negative or contaminated measurement is flagged out. |
| `facility_limits.csv` | Week × stage | Equipment, space and dock ceilings in completed-order equivalents. A blank field means the limit is inapplicable. A zero is a binding zero. |
| `weekly_plan.csv` | Scenario × week × order class | Net demand due in the same week, opening backlog on week 1, and eligible orders. Only standard cartons can qualify for 3PL. The forecast-calibrated version is exported separately. |
| `option_inputs.csv` | Option × resource or unique cost | Start week, added hours, physical increments, launch cost, weekly fixed cash, unit cost or fee, capacity cap and cost ID. Options have one service start week. Fixed and one-time costs are counted by their unique IDs. |
| `targets.csv` | Demand scenario | Minimum annual due-week service, maximum week-end backlog, decision date, and maximum first-year incremental cash. |

`data/processed` includes the validated historical capacity estimates, time-study medians, forecast evaluation and annual option economics. `data/scenarios` contains forecast-calibrated demand by class, full weekly simulations by option, the sensitivity grid, break-even conditions and 6,000 option-level probability draws. Each of three scenarios contains 500 shared draw IDs, each with four alternative results.

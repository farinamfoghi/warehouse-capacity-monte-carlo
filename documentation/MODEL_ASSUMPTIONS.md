# Model assumptions

## Warehouse and fulfillment

- Picking, packing and loading handle every internally fulfilled order. A completed order consumes its own class's median active minutes at each stage. The overview capacity for a fixed mix uses the weighted median-based stage times and the minimum applicable physical ceiling.
- Use observed productive hours for historical analysis. For future weeks, use the historical regular hours and recurring overtime, capped at 9 hours for picking, 20 for packing and 8 for loading. The caps remove the one-off year-end clearance effort from the forward staffing assumption. Preserve historical productivity ratios and the matched-calendar-week physical limits as planning assumptions.
- Current-week orders are all due in their release week. The 708 orders in the opening snapshot are already late and outside the service denominator. FIFO is oldest week first within an eligible fulfillment route. 3PL takes the oldest certified standard orders up to capacity, then the warehouse finishes the oldest remaining orders, splitting ties within each weekly batch proportionally by class. Initial backlog has no 3PL certificate. Whole-order allocation respects each stage's remaining minutes.
- Source cancellations are removed in their release week. Planning demand is already net. Current-week service is the count completed in that week divided by current-week net demand. Annual service pools numerators and denominators. A low-service week is counted separately. The backlog constraint is the maximum of the 52 week-end inventories, excluding the opening snapshot.
- The annual service floor is 95%. The Low, Base and High backlog limits are 1,200, 1,700 and 2,450 respectively. The first-year incremental cash caps are $410,000, $430,000 and $490,000.

## Forecast and alternatives

The lowest rolling-origin WAPE selects the short-horizon level model. The forecast's first four weeks anchor the raw Base plan's first four weeks. Retain the relative scenario size, classes and eligibility from the plan. The planned Q4 peak is a supplied seasonal profile. The available 52 weeks represent one historical annual cycle.

Current operations use the common hours and limits. Shift hours begin in week 3 with 62 added packing hours and nine loading hours. The 3PL can take 535 eligible standard orders per week starting week 5. Expansion becomes effective in week 10 by default, adds 13 picking, 99 packing and 34 loading hours, and raises active physical caps on those stages. These assumptions are inputs in the CSV contract. Scenario controls change selected inputs and rerun the decision.

## Cost and uncertainty

Paid regular time and scheduled recurring overtime form the common payroll. Incremental shift hours use the stated overtime rates. Expansion hours use regular rates. Count fixed operating charges only while active, and one-time setup or capital cash once at launch. The incremental internal variable line values the difference in internal completions versus same-world current operations at $0.82 per order. This records savings only on internal orders avoided net of additional activity. Total first-year cash adds the same-world common baseline. Cost per fulfilled order includes both.

Monte Carlo uses annual demand uncertainty and weekly autocorrelation. Weekly demand sigma is derived from the winner's rolling relative residuals, then scaled and bounded at 2.5%–8.5%. A 3.5% annual-level standard deviation, 0.55 weekly autocorrelation, processing variation, staffing-related labor and productivity, occasional equipment outages and 3PL shortfalls are explicit modeling assumptions. Workload pressure also lowers expected staffing productivity and raises equipment disruption risk. Shared draws are replayed against every alternative.

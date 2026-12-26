# Demand forecast evaluation

Twenty-five time-ordered origins forecast the following four weeks. This gives 100 errors per method, with partially overlapping target weeks. WAPE is total absolute error divided by actual volume. The winner is the lowest WAPE, with MAE used as a tie break.

| Method | MAE, orders | WAPE | RMSE, orders |
|---|---:|---:|---:|
| Last week | 155.46 | 6.25% | 196.62 |
| Damped local trend | 158.28 | 6.36% | 206.76 |
| Exponential smoothing | 169.09 | 6.80% | 217.41 |
| 8-week average | 181.83 | 7.31% | 236.96 |

The last-week level is 2,330 net orders per week. The management demand profiles provide the planned within-year peak and scenario spread. After anchoring those trajectories, Low is 117,172 orders, Base is 128,765, and High is 144,214. The short-horizon evaluation does not measure the accuracy of those annual totals. [Executed forecasting notebook](../notebooks/02_Demand_Forecasting.ipynb).

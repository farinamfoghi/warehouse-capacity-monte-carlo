# Stage capacity

| Stage | Standard active minutes | Bulky active minutes | Mean Base capacity under current operations |
|---|---:|---:|---:|
| Picking | 2.94 | 6.16 | 3,106 |
| Packing | 3.58 | 6.95 | 2,417 |
| Loading | 2.55 | 4.48 | 3,063 |

Packing is the usual constraint. At representative productive hours and physical limits, moving from 20% bulky orders to 40% reduces packing from 2,595 to 2,240 orders per week, a 13.7% loss of order-equivalent capacity. Quoted processing time refers to active handling minutes.

Holding the Base demand scenario, the shift lifts mean active-week packing capacity to 2,948, but packing still limits 36 of its 50 active weeks. Picking takes over in 12 weeks, and loading in two. Expansion raises packing to 3,510, after which picking limits 37 of 43 active weeks. The 3PL frees internal work by accepting eligible standard orders. It does not add minutes or physical slots to any stage.

The independent packing fixture gives 2,914 orders without the 30-hour intervention and 3,278 with it. In that fixture, loading becomes the bottleneck at 3,200 orders. The modeled facility can have a different binding stage based on the week and mix. [Executed capacity notebook](../notebooks/03_Capacity_Analysis.ipynb).

## December 29, 2026 – IslandOps slider testing

**Baseline (0, 0)**
- 4 products at risk.
- 271 units to reorder.

**First slider (1, 0)**
- 5 products at risk.
- 355 units to reorder.

**Second slider (0, 1)**
- 4 products at risk.
- 274 units to reorder.

**Conclusion:** The first slider had a larger impact on reorder quantities. The second slider slightly increased the reorder recommendation.

*Tested using built-in synthetic sample data.*
## December 29, 2026 – Forecast window comparison

Tested using built-in synthetic sales data.

| Metric | 7-day | 14-day |
|---|---:|---:|
| Forecast error | 3.2 | 3.3 |
| Yesterday's forecast error | 4.3 | 4.3 |
| Products at risk | 4 | 5 |
| Units to reorder | 271 | 286 |

**Decision:** Keep the 7-day moving average because it had slightly lower forecast error in this test.

**Reason:** The 7-day forecast performed marginally better than the 14-day forecast and recommended fewer units to reorder.

*Note: Results are based on fictional sample data, not real customer records.*
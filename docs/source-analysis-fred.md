# Source Analysis: FRED API

## Series ingested
| Series | Description | Frequency |
|---|---|---|
| DGS10 | US 10-year Treasury yield | Daily |
| DGS2 | US 2-year Treasury yield | Daily |
| FEDFUNDS | Federal funds effective rate | Monthly |
| CPIAUCSL | US Consumer Price Index | Monthly |
| UNRATE | US unemployment rate | Monthly |
| DEXINUS | INR per USD exchange rate | Daily |

## Findings and design decisions
1. **Values arrive as strings** with inconsistent formatting → cast to DECIMAL in silver.
2. **Missing values are "."** (market holidays) → kept as-is in bronze, converted to NULL in silver, counted as a data quality metric.
3. **Mixed frequencies** (daily/monthly; monthly dated 1st of month) → single long-format silver table; monthly aggregation in gold.
4. **Late-arriving and revised data** (DEXINUS ~1 week lag, CPI ~1 month lag, revisions common) → lookback window on each run + MERGE (upsert) on (series_id, observation_date) for idempotent loads.
5. **API supports `observation_start`** → initial full backfill once, then daily incremental loads from (watermark − lookback).
6. **Volume:** ~47k rows total; FRED validates pipeline patterns, high-volume data comes from the crypto source.



## Project focus (updated)
**Question:** What drives the Indian rupee: US interest rates, inflation, oil prices, or global risk?

## Final series list
| Series | Driver | Frequency |
|---|---|---|
| DEXINUS | Target: INR per USD | Daily |
| DGS10, DGS2 | US interest rates | Daily |
| FEDFUNDS | US policy rate | Monthly |
| CPIAUCSL | US inflation | Monthly |
| DCOILBRENTEU | Brent crude oil | Daily |
| DTWEXBGS | Broad US dollar index | Daily |
| VIXCLS | Global risk sentiment | Daily |
| IRSTCI01INM156N | India call money rate | Monthly |

## Source freshness check
- `INDCPIALLMINMEI` (India CPI via OECD) was found **discontinued**: last data March 2025, last update May 2025.
- Replacement: **MoSPI CPI API** (official, api.mospi.gov.in), planned as a second source using token-based authentication.
- `UNRATE` dropped: weak relevance to the rupee question.
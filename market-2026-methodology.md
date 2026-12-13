# Türkiye 2026 · Gold and USD/TRY

Historical market-analysis case study. **Cutoff: 11 December 2026. Prepared: 13 December 2026. Q4 is incomplete.**

The 16-page Turkish visual report compares a calculated TRY-per-gram gold reference with USD/TRY across Q1–Q4. It uses public observed prices, not synthetic data or forecasts.

## Main results

From the 31 December 2025 baseline to 11 December 2026:

| Measure | Change |
|---|---:|
| TCMB USD/TRY selling reference | +19.08% |
| Calculated gram-gold TRY reference | +2.86% |
| Kitco gold in USD per troy ounce | -13.61% |
| Gram minus USD simple return difference | -16.21 percentage points |

Quarterly gram-reference changes: **Q1 +12.02%, Q2 -9.95%, Q3 +8.97%, Q4-to-date -6.43%.** Q4 covers October 1–December 11 and must not be interpreted as a full-quarter result.

## Source observations

- [Kitco gold archive](https://www.kitco.com/charts/historical/gold): 248 New York daily closes, including the 2025 baseline.
- [TCMB original XML example](https://www.tcmb.gov.tr/kurlar/202612/11122026.xml): 235 USD reference-rate bulletins, including the baseline. Original XML documents, bulletin dates, request URLs and SHA-256 hashes are archived.
- 235 dates join one-to-one; this provides **234 return intervals in 2026**. Thirteen gold dates without TCMB bulletins are excluded. Missing dates are not forward-filled.

Exact URLs and source hashes are in `sources.json` and `fx-fetch.json`. The external archive calendar was used only to enumerate TCMB publication dates; its price values are not used.

## Definitions that change interpretation

Gram reference = Kitco gold USD/oz × same-date TCMB USD/TRY ForexSelling ÷ 31.1034768.

This is a calculated reference, not an executable bank or jewellery-shop price. TCMB 15:30 and New York close are not simultaneous. Retail premiums, bid/ask spreads, commissions, taxes, interest and inflation are outside the calculation. All comparisons are nominal.

Period return uses the last shared observation before the period as its baseline. The exact arithmetic bridge is:

`gram return = gold USD return + FX return + gold USD return × FX return`.

The gram/USD relative return uses a ratio of gross returns; it is different from the simple percentage-point return gap. The decomposition is an identity, not a causal model.

Risk uses matched observation intervals. Some intervals span multiple days around Turkish holidays. Sample standard deviation uses `ddof=1` and is not annualized. Maximum drawdown includes the period baseline and uses matched closing prices; it is not an intraday loss measure. P05/P95 distribution markers are not confidence bounds. Return correlations are descriptive and use asynchronous observations.

## Reproduce

Python 3 with NumPy, pandas and ReportLab:

```bash
python -m pip install -r requirements.txt
python analysis.py --input-dir . --output-dir ./reproduced
python build_report.py --analysis-dir ./reproduced --output ./report.pdf
```

Data reproduction runs offline from archived inputs. PDF rendering uses Arial from Windows, or DejaVu Sans at the standard Linux font path. The output folder is rebuilt by the analysis command.

## Contents

- `raw/`: the original Kitco response and TCMB XML bulletins.
- `fx-fetch.json`: publication URLs, bulletin dates and source hashes.
- `analysis/`: paired CSV/JSON observations, independent source tables, period summaries, SQLite database, SQL queries and validation record.
- `analysis.py`: reproducible calculations and numerical reconciliations.
- `build_report.py`, `market_report_core.py`: vector PDF rendering code.

Checks cover source-date identity, uniqueness and one-to-one joins, positive prices, gold daily price ranges, strict cutoff, compounded returns, quarter-to-year reconciliation, exact decomposition, relative-return identity, interval counts, SQLite integrity and SQL execution. Quarter/YTD endpoints were additionally recomputed from original XML and JSON inputs using Decimal arithmetic.

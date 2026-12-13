# Data Analytics Portfolio

Operations, workforce and market analytics by **Oğuzhan Şeker**.

Three analytical projects: industrial operations and HR case studies use fictional companies and fully synthetic records; the 2026 gold/FX study uses public historical market observations. No employer or employee data is included. Synthetic case results are not real employment achievements.

**[Operations + HR visual portfolio · 12 pages](analytics-portfolio.pdf)** · **[2026 gold / USD-TRY report · 16 pages](market-2026-report.pdf)**

| Case study | Reporting focus | Explore |
|---|---|---|
| **Terralith Materials · Operations** | Crusher production and dispatch, plant performance, asphalt planning | [PDF](operations-report.pdf) · [SQL](operations-analysis.sql) · [Methods](operations-methodology.md) |
| **Asteron Digital · HR Analytics** | Headcount, retention, recruitment, pay and workforce capacity | [PDF](hr-report.pdf) · [SQL](hr-analysis.sql) · [Methods](hr-methodology.md) |
| **Türkiye 2026 · Gold & USD/TRY** | Q1–Q4 returns, FX decomposition, drawdowns, volatility and return correlations | [PDF](market-2026-report.pdf) · [SQL](market-2026-analysis.sql) · [Methods](market-2026-methodology.md) |

## Operations reporting

![Material flow from crushers to dispatch, transfer and stock](operations-preview.png)

Monthly production pivots, material flows, stock coverage, daily production calendars and a shift-capacity sensitivity matrix. **5,475 synthetic daily records**, two crushers and one asphalt plant, January–December 2025.

The model reconciles stock movements and internal transfers. Plan attainment uses sums of actual and planned output; closing stock uses the last selected date. Aggregate and asphalt are reported as distinct processing stages.

## HR analytics

![Department turnover and retention cohorts](hr-preview.png)

Headcount planning, turnover and retention cohorts, recruitment funnels, salary distributions, absence, overtime, performance and training. **420 opening employees + 168 hires − 94 exits = 494 closing employees.** Seven synthetic tables cover 2025.

Daily headcount exposure supplies turnover denominators. Immature retention cohorts remain blank. Recruitment stage comparisons use a defined observation cohort; FTE and active days inform salary and capacity calculations.

## Türkiye 2026 · Gold and USD/TRY

![2026 quarterly gold and USD/TRY analysis](market-2026-preview.png)

**Public market data · cutoff 11 December 2026 · Q4 incomplete.** A 16-page report with eight quarter-specific pages, return-contribution waterfalls, daily heatmaps, rolling volatility, drawdowns, a monthly pivot and a historical TL 100,000 comparison.

From the 31 December 2025 baseline, USD/TRY rose **19.08%**, while the calculated gram-gold reference rose **2.86%**. Kitco gold fell **13.61% in USD**. The calculated gram reference combines Kitco New York gold closes with same-date TCMB selling rates; it is not a retail gold quote. Results are nominal and exclude costs, spreads and interest.

**[Read the report](market-2026-report.pdf)** · [Paired daily CSV](market-2026-daily.csv) · [Python calculations](market-2026-analysis.py) · [SQL](market-2026-analysis.sql) · [Complete source archive](market-2026-source.zip) · [Definitions and sources](market-2026-methodology.md)

## Explore the implementation

- [Operations SQL queries](operations-analysis.sql) and [HR SQL queries](hr-analysis.sql).
- [Operations data generator](generate_operations_data.py), seed `74125`.
- [HR data generator](generate_hr_data.py), seed `51827`.
- **[Download all datasets, SQLite databases, authored visual components and interactive dashboards](source-data-and-dashboards.zip)**.

The complete archive preserves the project folders, detailed metric notes, integrity checks and compiled dashboard builds. Dashboard labels and detailed source notes are in Turkish.

## Run the interactive dashboards

Download and extract the source archive. From its extracted root, with Python 3:

```bash
python -m http.server 8000
```

Open `http://localhost:8000/dashboards/operations/` or `http://localhost:8000/dashboards/hr/`. Keep each dashboard HTML beside its data snapshot. These are downloadable interactive applications; GitHub's file preview shows their source.

## Reproduce the synthetic datasets

The generators use only Python's standard library. After cloning this repository:

```bash
python generate_operations_data.py --output-dir ./reproduced/operations
python generate_hr_data.py --output-dir ./reproduced/hr
```

Generators rebuild files in the specified output folder. In the complete source archive, `python scripts/check_package.py` verifies dashboard hashes, SQLite integrity and the included analysis queries.

## Tools and scope

Python · SQLite / SQL · React / JavaScript · visual PDF reporting. The archive includes an operations DAX draft for adaptation; no validated PBIX file is claimed. Planning scenarios are illustrative and do not constitute forecasts, optimized schedules or real-company performance improvements.

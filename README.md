# Data Analytics Portfolio

Production, dispatch and workforce reporting by **Oğuzhan Şeker**.

Two independent case studies built with fictional companies and fully synthetic records. The work demonstrates reporting methods drawn from industrial operations and HR analytics. No employer or employee data is included; the case results are not real employment achievements.

**[Open the complete visual portfolio · 12 pages](analytics-portfolio.pdf)**

| Case study | Reporting focus | Explore |
|---|---|---|
| **Terralith Materials · Operations** | Crusher production and dispatch, plant performance, asphalt planning | [PDF](operations-report.pdf) · [SQL](operations-analysis.sql) · [Methods](operations-methodology.md) |
| **Asteron Digital · HR Analytics** | Headcount, retention, recruitment, pay and workforce capacity | [PDF](hr-report.pdf) · [SQL](hr-analysis.sql) · [Methods](hr-methodology.md) |

## Operations reporting

![Material flow from crushers to dispatch, transfer and stock](operations-preview.png)

Monthly production pivots, material flows, stock coverage, daily production calendars and a shift-capacity sensitivity matrix. **5,475 synthetic daily records**, two crushers and one asphalt plant, January–December 2025.

The model reconciles stock movements and internal transfers. Plan attainment uses sums of actual and planned output; closing stock uses the last selected date. Aggregate and asphalt are reported as distinct processing stages.

## HR analytics

![Department turnover and retention cohorts](hr-preview.png)

Headcount planning, turnover and retention cohorts, recruitment funnels, salary distributions, absence, overtime, performance and training. **420 opening employees + 168 hires − 94 exits = 494 closing employees.** Seven synthetic tables cover 2025.

Daily headcount exposure supplies turnover denominators. Immature retention cohorts remain blank. Recruitment stage comparisons use a defined observation cohort; FTE and active days inform salary and capacity calculations.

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

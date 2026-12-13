# Asteron Digital · HR Analytics

## Business questions

1. How do hires and exits explain the gap between headcount and plan?
2. Which departments and hiring cohorts show higher turnover or lower retention?
3. Where does recruitment conversion fall, and how long do filled jobs take?
4. How do pay bands, absence, overtime and training completion vary across groups?

## Model and measures

Seven tables: employees, employee_month, requisitions, candidates, training, performance and headcount_plan. Person-level employee IDs link events; employee-month rows provide exposure denominators. No real names or demographic records are present.

Turnover = exits / daily average headcount. Daily average headcount = active person-days / calendar days. Annual turnover is not an average of monthly percentages. The exit date is the first inactive day.

Retention cohorts include 2025 hires. A day-30/60/90/180 cell is reported only after the last hire in that monthly cohort has reached the observation horizon. Immature cells remain blank.

The recruitment funnel uses jobs opened January–September 2025, observed at 31 December. Stages are cumulative and nested. This scope differs from all 168 hires during the year. Time to fill runs from job opening to accepted offer for filled roles; open-job age is shown separately.

Salary distributions show monthly full-time-equivalent base pay at the selected period end. Compa-ratio uses fictional band midpoints. Groups with fewer than five employees are not displayed in department-level comparisons. Box plots show P10–P90, P25–P75 and the median.

Absence = unplanned absence hours / planned working hours. Overtime is outside the scheduled-hour reconciliation. Training completion includes assignments whose due date has passed. Performance and training comparisons do not establish causal impact.

## Inspect

- [Six-page visual report](hr-report.pdf)
- [Queries](hr-analysis.sql)
- [Source tables, detailed Turkish metric notes and checks](source-data-and-dashboards.zip)
- [Authored dashboard code](source-data-and-dashboards.zip)

All company, compensation, candidate, employee and assessment data is synthetic. This case study does not support real personnel decisions.

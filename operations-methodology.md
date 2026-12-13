# Terralith Materials · Operations Reporting

## Business questions

1. Which plant, product or month is below its production or dispatch plan?
2. How much output is dispatched, transferred internally or retained in stock?
3. Which product stocks cover too many or too few days of recent demand?
4. What theoretical shift length is needed for an asphalt demand scenario?

## Model and measures

| Table | Grain | Role |
|---|---|---|
| crusher_daily | day × crusher × product | production, external dispatch, internal transfer and stock |
| asphalt_daily | day × asphalt mix | production and recipe-based material consumption |
| plant_daily | day × plant | production and operating hours without product-level duplication |
| raw_material_daily | day × material | bitumen and filler stock movements |

Plan attainment is `SUM(actual) / SUM(plan)`. Ratios are recalculated after filtering, not averaged across rows. Closing stock is taken from the last selected date, not summed over time.

The stock balance is opening + production − external dispatch − internal transfer = closing. Transfers from crushers reconcile to aggregate consumption at the asphalt plant. Aggregate and asphalt are separate processing stages and are not added as a final-output total.

Operating share is runtime / scheduled hours; it is not OEE. Stock coverage uses recent calendar-day average demand. The scenario is a deterministic illustration, not a demand forecast or an optimized production schedule. Asphalt assumptions are 108 tonnes/hour, 5% bitumen and 1% filler; downtime and quality loss are outside that theoretical calculation.

## Inspect

- [Six-page visual report](operations-report.pdf)
- [Queries](operations-analysis.sql)
- [Source tables, detailed Turkish metric notes and checks](source-data-and-dashboards.zip)
- [Authored dashboard code](source-data-and-dashboards.zip)

All records, plant identities, capacities and recipes are fictional. No financial or operational improvement is asserted for a real employer.

-- Historical observations, not a forecast. Prices are nominal.
-- The derived gram reference combines asynchronous same-date observations.
SELECT period,series,base_date,end_date,observations,base,close,
  100.0*return AS return_pct,100.0*mdd AS max_drawdown_pct,
  100.0*std_return AS interval_volatility_pct
FROM period_metrics WHERE period IN ('Q1','Q2','Q3','Q4','2026 YTD');

-- Exact arithmetic bridge. Components are percentage-point contributions.
WITH r AS (
 SELECT period,
 MAX(CASE WHEN series='gold_try_g' THEN return END) AS gram_return,
 MAX(CASE WHEN series='gold_usd_oz' THEN return END) AS ounce_return,
 MAX(CASE WHEN series='usdtry_sell' THEN return END) AS fx_return
 FROM period_metrics GROUP BY period)
SELECT period,100*ounce_return AS ounce_pp,100*fx_return AS fx_pp,
 100*ounce_return*fx_return AS interaction_pp,100*gram_return AS gram_pct,
 gram_return-(ounce_return+fx_return+ounce_return*fx_return) AS residual
FROM r;

-- No forward fill: one row for each shared observation date.
SELECT month,COUNT(*) AS observations,
 AVG(gold_try_g) AS average_reference_gram_try,
 AVG(usdtry_sell) AS average_usdtry,
 SUM(CASE WHEN gold_try_g_ret>0 THEN 1 ELSE 0 END) AS gram_up_intervals
FROM daily WHERE date>='2026-01-01' GROUP BY month;

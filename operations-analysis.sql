-- SQLite 3. Kaynak: deterministik sentetik portfolyo kayıtları.
-- Bu sorgular portfolio.sqlite üzerinde çalıştırılmıştır.

-- 1. Konkasör üretim / sevkiyat: ay x tesis x ürün.
SELECT month,plant,product,SUM(plan_t) AS production_plan_t,SUM(actual_t) AS production_t,
 SUM(dispatch_plan_t) AS dispatch_plan_t,SUM(dispatch_t) AS dispatch_t,
 100.0*SUM(actual_t)/NULLIF(SUM(plan_t),0) AS production_attainment_pct,
 100.0*SUM(dispatch_t)/NULLIF(SUM(dispatch_plan_t),0) AS dispatch_attainment_pct
FROM crusher_daily GROUP BY month,plant,product;

-- 2. Genel tesisler: süreçler ayrı tutulur. Agrega + asfalt nihai çıktı olarak toplanmaz.
SELECT month,plant,process,SUM(plan_t) AS plan_t,SUM(actual_t) AS actual_t,
 SUM(scheduled_h) AS scheduled_h,SUM(runtime_h) AS runtime_h,SUM(downtime_h) AS downtime_h,
 100.0*SUM(runtime_h)/NULLIF(SUM(scheduled_h),0) AS runtime_share_pct
FROM plant_daily GROUP BY month,plant,process;

-- 3. Asfalt: reçete x ay. Tüketim senaryodaki sabit reçeteye dayanır. Kalite testi değildir.
SELECT month,mix,SUM(plan_t) AS plan_t,SUM(actual_t) AS actual_t,
 SUM(bitumen_t) AS bitumen_t,SUM(filler_t) AS filler_t,
 SUM(aggregate_0_5_t+aggregate_5_12_t+aggregate_12_22_t) AS aggregate_t
FROM asphalt_daily GROUP BY month,mix;

-- 4. Stok kapanışı bir akış değildir. Seçili dönemin son gününden alınır.
SELECT material,closing_t FROM raw_material_daily
WHERE date=(SELECT MAX(date) FROM raw_material_daily WHERE month='2025-12');

-- SQLite. Tamamen sentetik HR portfolyo kayıtları.

-- 1. Aylık departman kadrosu ve kişi-gün paydası.
SELECT month, department,
 SUM(opening_active) AS opening_headcount,
 SUM(hire_flag) AS hires, SUM(exit_flag) AS exits,
 SUM(end_active) AS closing_headcount,
 1.0*SUM(active_days)/MAX(month_days) AS average_daily_headcount
FROM employee_month GROUP BY month,department;

-- 2. 2025 devir oranı. Aylık oranların ortalaması alınmaz.
SELECT department,
 SUM(exit_flag) AS exits,
 1.0*SUM(active_days)/365 AS average_daily_headcount,
 365.0*SUM(exit_flag)/NULLIF(SUM(active_days),0) AS turnover,
 365.0*SUM(voluntary_exit)/NULLIF(SUM(active_days),0) AS voluntary_turnover
FROM employee_month GROUP BY department;

-- 3. Açılış kohortuna göre işe alım hunisi.
SELECT source, COUNT(applied_date) AS applied,
 COUNT(screen_date) AS screened, COUNT(interview_date) AS interviewed,
 COUNT(offer_date) AS offered, COUNT(accepted_date) AS accepted,
 COUNT(start_date) AS started
FROM candidates WHERE mature_cohort=1 GROUP BY source;

-- 4. Medyan hesabı için ilan bazında dolum süresi girdileri.
SELECT requisition_id, department,
 julianday(accepted_date)-julianday(opened_date) AS time_to_fill_days
FROM requisitions
WHERE opened_date BETWEEN '2025-01-01' AND '2025-09-30'
 AND accepted_date IS NOT NULL;

-- 5. Dönem sonu ücret dağılımı ve bant oranı girdileri.
SELECT employee_id,department,level,salary_fte_eur,
 salary_fte_eur/salary_midpoint_eur AS compa_ratio
FROM employee_month WHERE month='2025-12' AND end_active=1;

-- 6. Kapasite ve devamsızlık.
SELECT department,SUM(scheduled_h) AS scheduled_h,
 SUM(absence_h) AS absence_h,
 SUM(absence_h)/NULLIF(SUM(scheduled_h),0) AS absence_rate,
 SUM(overtime_h)/NULLIF(SUM(fte*active_days/month_days),0) AS overtime_per_fte_month
FROM employee_month GROUP BY department;

-- 7. Eğitim atama kohortunda tamamlama.
SELECT department,course,COUNT(*) AS assignments,
 SUM(completed) AS completed,
 1.0*SUM(completed)/COUNT(*) AS completion_rate
FROM training WHERE eligible=1 GROUP BY department,course;

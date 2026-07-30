# Databricks notebook source
# DBTITLE 1,Time Analysis
# MAGIC %md
# MAGIC # Investigation_3_Time Analysis
# MAGIC
# MAGIC **Dataset:** `workspace.sap_main.loans`

# COMMAND ----------

# DBTITLE 1,Query 3A - Monthly Default Rate Trend
# MAGIC %sql
# MAGIC WITH monthly_defaults AS(
# MAGIC   SELECT 
# MAGIC   DATE_FORMAT(default_date, 'yyyy-MM') AS default_month,
# MAGIC   COUNT(*) AS total_defaults,
# MAGIC   SUM(loan_amount) AS default_value
# MAGIC FROM workspace.sap_main.loans
# MAGIC WHERE loan_status = 'Defaulted'
# MAGIC GROUP BY DATE_FORMAT(default_date, 'yyyy-MM')
# MAGIC )
# MAGIC SELECT
# MAGIC default_month,
# MAGIC total_defaults,
# MAGIC default_value,
# MAGIC LAG(total_defaults)
# MAGIC OVER(ORDER BY default_month)
# MAGIC AS mom_change,
# MAGIC ROUND((total_defaults - LAG(total_defaults) OVER(ORDER BY default_month)) * 100.0 /
# MAGIC LAG(total_defaults) OVER(ORDER BY default_month),2) AS mom_percent_change,
# MAGIC AVG(total_defaults) OVER(ORDER BY default_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS moving_average_3_month
# MAGIC FROM monthly_defaults
# MAGIC ORDER BY default_month;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT DATE_FORMAT(default_date, 'yyyy-MM') AS month, 
# MAGIC COUNT(*) AS defaults
# MAGIC FROM workspace.sap_main.loans
# MAGIC WHERE loan_status = 'Defaulted'
# MAGIC GROUP BY month
# MAGIC ORDER BY defaults DESC;

# COMMAND ----------

# DBTITLE 1,Query 3B - Institutional Default Timing
# MAGIC %sql
# MAGIC WITH institution_stats AS(
# MAGIC   SELECT 
# MAGIC   institution_id,
# MAGIC   COUNT(*) AS total_loans,
# MAGIC   SUM(CASE WHEN loan_status = 'Defaulted' THEN 1 ELSE 0 END) AS total_defaults,
# MAGIC   AVG(DATEDIFF(default_date, disbursement_date)) AS avg_days_to_default,
# MAGIC   SUM(CASE WHEN loan_status = 'Defaulted' THEN loan_amount ELSE 0 END) AS defaulted_amount
# MAGIC FROM workspace.sap_main.loans
# MAGIC GROUP BY institution_id)
# MAGIC SELECT *,
# MAGIC ROUND(total_defaults*100.0/total_loans,2) AS default_rate,
# MAGIC AVG(avg_days_to_default) OVER() AS overall_avg,
# MAGIC CASE 
# MAGIC WHEN avg_days_to_default < AVG(avg_days_to_default) OVER() THEN 'RED'
# MAGIC ELSE 'GREEN'
# MAGIC END AS partnership_status
# MAGIC FROM institution_stats
# MAGIC ORDER BY avg_days_to_default;

# COMMAND ----------

# DBTITLE 1,Query 3C - Cohort Default Tracking
# MAGIC %sql
# MAGIC SELECT 
# MAGIC   DATE_FORMAT(disbursement_date, 'yyyy-MM') AS cohort_month,
# MAGIC   COUNT(*) AS total_loans,
# MAGIC   SUM(CASE WHEN loan_status = 'Defaulted' THEN 1 ELSE 0 END) AS defaulted_loans,
# MAGIC   ROUND((SUM(CASE WHEN loan_status = 'Defaulted' THEN 1 ELSE 0 END) * 100.0) / COUNT(*), 2) AS default_rate_pct,
# MAGIC   months_between(CURRENT_DATE(), MIN(disbursement_date)) AS cohort_age,
# MAGIC   CASE 
# MAGIC   WHEN months_between(CURRENT_DATE(), MIN(disbursement_date)) < 12 THEN 'Immature'
# MAGIC   WHEN months_between(CURRENT_DATE(), MIN(disbursement_date)) BETWEEN 12 AND 24 THEN 'Maturing'
# MAGIC   ELSE 'Mature'
# MAGIC   END AS maturity_status
# MAGIC FROM workspace.sap_main.loans
# MAGIC GROUP BY cohort_month
# MAGIC ORDER BY default_rate_pct DESC;

# COMMAND ----------

# DBTITLE 1,Query 3D - Cumulative Financial Loss
# MAGIC %sql
# MAGIC WITH monthly_loss AS(
# MAGIC SELECT 
# MAGIC   DATE_FORMAT(default_date, 'yyyy-MM') AS default_month,
# MAGIC   SUM(loan_amount) AS monthly_loss_cr
# MAGIC FROM workspace.sap_main.loans
# MAGIC WHERE loan_status = 'Defaulted'
# MAGIC GROUP BY default_month)
# MAGIC SELECT
# MAGIC default_month,
# MAGIC monthly_loss_cr,
# MAGIC SUM(monthly_loss_cr)
# MAGIC OVER(ORDER BY default_month) AS cumulative_loss,
# MAGIC monthly_loss_cr - LAG(monthly_loss_cr) OVER(ORDER BY default_month) AS loss_acceleration
# MAGIC FROM monthly_loss;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC YEAR(default_date) AS default_year,
# MAGIC QUARTER(default_date) AS quarter,
# MAGIC SUM(loan_amount) AS quarterly_loss
# MAGIC FROM workspace.sap_main.loans
# MAGIC WHERE loan_status = 'Defaulted'
# MAGIC GROUP BY default_year, quarter
# MAGIC ORDER BY default_year, quarter;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC YEAR(default_date) AS default_year,
# MAGIC SUM(loan_amount) AS yearly_loss
# MAGIC FROM workspace.sap_main.loans
# MAGIC WHERE loan_status = 'Defaulted'
# MAGIC GROUP BY default_year;

# COMMAND ----------

# DBTITLE 1,Query 3E - Repayment Behavior Trends
# MAGIC %sql
# MAGIC SELECT 
# MAGIC   DATE_FORMAT(disbursement_date, 'yyyy-MM') AS cohort_month,
# MAGIC   COUNT(*) AS total_loans,
# MAGIC   SUM(CASE WHEN loan_status = 'Closed' THEN 1 ELSE 0 END) AS closed_count,
# MAGIC   SUM(CASE WHEN loan_status = 'Active' THEN 1 ELSE 0 END) AS active_count,
# MAGIC   SUM(CASE WHEN loan_status IN ('Defaulted', 'Overdue') THEN 1 ELSE 0 END) AS at_risk_count,
# MAGIC   ROUND((SUM(CASE WHEN loan_status = 'Closed' THEN 1 ELSE 0 END) * 100.0) / COUNT(*), 2) AS closure_rate_pct, 
# MAGIC   ROUND(SUM(CASE WHEN loan_status = 'Active' THEN 1 ELSE 0 END)*1.0/ NULLIF(SUM(CASE WHEN loan_status = 'Closed' THEN 1 ELSE 0 END),0),2) AS active_closed_ratio,
# MAGIC   ROUND((SUM(CASE WHEN loan_status IN ('Closed', 'Active') THEN 1 ELSE 0 END)*100.0)/COUNT(*),2) AS healthy_portfolio_pct
# MAGIC FROM workspace.sap_main.loans
# MAGIC GROUP BY cohort_month
# MAGIC ORDER BY closure_rate_pct DESC;

# COMMAND ----------

# DBTITLE 1,Data Validation Check (Run First)
# MAGIC %sql
# MAGIC -- Run this query to verify your environment is ready
# MAGIC -- This is NOT a graded query - just a system check
# MAGIC
# MAGIC SELECT 
# MAGIC   COUNT(*) AS total_loans,
# MAGIC   MIN(disbursement_date) AS earliest_disbursement,
# MAGIC   MAX(disbursement_date) AS latest_disbursement,
# MAGIC   COUNT(DISTINCT EXTRACT(YEAR FROM disbursement_date)) AS year_span,
# MAGIC   COUNT(CASE WHEN default_date IS NOT NULL THEN 1 END) AS loans_with_default_date
# MAGIC FROM workspace.sap_main.loans;
# MAGIC
# MAGIC -- Expected: ~5000 loans, date range 2020-2024, multiple years, some defaults with dates
# MAGIC -- If you see 0 loans or errors, contact support before proceeding
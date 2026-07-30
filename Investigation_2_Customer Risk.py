# Databricks notebook source
# DBTITLE 1,Customer Risk Analysis
# MAGIC %md
# MAGIC # Investigation_2 Customer Risk Analysis
# MAGIC
# MAGIC **Dataset:** `workspace.sap_main.loans`

# COMMAND ----------

# DBTITLE 1,Data Validation
# MAGIC %sql
# MAGIC SELECT 
# MAGIC   COUNT(*) AS total_loans,
# MAGIC   COUNT(DISTINCT customer_id) AS unique_customers,
# MAGIC   COUNT(DISTINCT l.customer_id) AS customers_with_loans,
# MAGIC   MIN(loan_amount) AS min_loan,
# MAGIC   MAX(loan_amount) AS max_loan,
# MAGIC   COUNT(DISTINCT CASE WHEN loan_status = 'Defaulted' THEN customer_id END) AS customers_with_defaults
# MAGIC FROM workspace.sap_main.loans l;

# COMMAND ----------

# DBTITLE 1,Query 2A - CIBIL Segmentation
# MAGIC %sql
# MAGIC SELECT 
# MAGIC   CASE 
# MAGIC     WHEN c.cibil_score < 600 THEN '<600'
# MAGIC     WHEN c.cibil_score BETWEEN 600 AND 650 THEN '600-650'
# MAGIC     WHEN c.cibil_score BETWEEN 651 AND 700 THEN '651-700'
# MAGIC     WHEN c.cibil_score BETWEEN 701 AND  750 THEN '701-750'
# MAGIC     ELSE '750+'
# MAGIC   END AS cibil_segment,
# MAGIC   COUNT(*) AS total_loans,
# MAGIC   SUM(CASE WHEN l.loan_status = 'Defaulted' THEN 1 ELSE 0 END) AS defaulted_count,
# MAGIC   ROUND(SUM(CASE WHEN l.loan_status = 'Defaulted' THEN 1 ELSE 0 END) * 100.0/ COUNT(*), 2) AS default_rate_pct,
# MAGIC   SUM(l.loan_amount) AS total_exposure, SUM(CASE WHEN l.loan_status = 'Defaulted' THEN l.loan_amount ELSE 0 END) AS defaulted_value
# MAGIC FROM workspace.sap_main.loans l
# MAGIC JOIN workspace.sap_main.customers c ON l.customer_id = c.customer_id
# MAGIC GROUP BY 
# MAGIC   CASE 
# MAGIC     WHEN c.cibil_score <600 THEN '<600'
# MAGIC     WHEN c.cibil_score BETWEEN 600 AND 650 THEN '600-650'
# MAGIC     WHEN c.cibil_score BETWEEN 651 AND 700 THEN '651-700'
# MAGIC     WHEN c.cibil_score BETWEEN 701 AND 750 THEN '701-750'
# MAGIC     ELSE '750+'
# MAGIC   END
# MAGIC ORDER BY default_rate_pct DESC;

# COMMAND ----------

# DBTITLE 1,Query 2B - Age-Based Risk
# MAGIC %sql
# MAGIC SELECT 
# MAGIC   CASE 
# MAGIC     WHEN c.age BETWEEN 18 AND 24 THEN '18-24'
# MAGIC     WHEN c.age BETWEEN 25 AND 35 THEN '25-35'
# MAGIC     WHEN c.age BETWEEN 36 AND 45 THEN '36-45'
# MAGIC     WHEN c.age BETWEEN 46 AND 60 THEN '46-60'
# MAGIC     ELSE '60+'
# MAGIC   END AS age_group,
# MAGIC   COUNT(*) AS total_loans,
# MAGIC   SUM(CASE WHEN l.loan_status = 'Defaulted' THEN 1 ELSE 0 END) AS defaulted_count,
# MAGIC   ROUND((SUM(CASE WHEN l.loan_status = 'Defaulted' THEN 1 ELSE 0 END) * 100.0) / COUNT(*), 2) AS default_rate_pct,
# MAGIC   SUM(loan_amount) as total_exposure,
# MAGIC   ROUND(AVG(loan_amount), 2) AS avg_loan_size,
# MAGIC   SUM(CASE WHEN loan_status = 'Defaulted' THEN loan_amount ELSE 0 END) AS defaulted_amount
# MAGIC FROM workspace.sap_main.loans l
# MAGIC JOIN workspace.sap_main.customers c ON l.customer_id = c.customer_id
# MAGIC GROUP BY age_group
# MAGIC ORDER BY default_rate_pct DESC;

# COMMAND ----------

# DBTITLE 1,Query 2C - Income-Based Default Analysis
# MAGIC %sql
# MAGIC WITH income_data AS(
# MAGIC   SELECT 
# MAGIC   CASE 
# MAGIC     WHEN c.annual_income < 300000 THEN '<3L'
# MAGIC     WHEN c.annual_income BETWEEN 300000 AND 600000 THEN '3L-6L'
# MAGIC     WHEN c.annual_income BETWEEN 600001 AND 1200000 THEN '6L-12L'
# MAGIC     ELSE '12L+'
# MAGIC   END AS income_segment,
# MAGIC   loan_status, loan_amount
# MAGIC FROM workspace.sap_main.loans l
# MAGIC JOIN workspace.sap_main.customers c ON l.customer_id = c.customer_id)
# MAGIC SELECT income_segment, COUNT(*) AS total_loans, SUM(CASE WHEN loan_status = 'Defaulted' THEN 1 ELSE 0 END) AS defaults, 
# MAGIC ROUND(SUM(CASE WHEN loan_status = 'Defaulted' THEN 1 ELSE 0 END) * 100.0/COUNT(*),2) AS default_rate,
# MAGIC SUM(CASE WHEN loan_status = 'Defaulted' THEN loan_amount ELSE 0 END) AS defaulted_amount,
# MAGIC ROUND(SUM(CASE WHEN loan_status = 'Defaulted' THEN 1 ELSE 0 END)*100.0/ SUM(SUM(CASE WHEN loan_status = 'Defaulted' THEN 1 ELSE 0 END)) OVER(),2) AS default_percentage,
# MAGIC SUM(CASE WHEN loan_status = 'Active' THEN loan_amount ELSE 0 END) AS active_value, 
# MAGIC SUM(CASE WHEN loan_status = 'Defaulted' THEN loan_amount ELSE 0 END) AS default_value
# MAGIC FROM income_data
# MAGIC GROUP BY income_segment;

# COMMAND ----------

# DBTITLE 1,Query 2D - Employment + Income Combined
# MAGIC %sql
# MAGIC SELECT 
# MAGIC   c.employment_type,
# MAGIC   CASE 
# MAGIC     WHEN c.annual_income < 300000 THEN '<3L'
# MAGIC     WHEN c.annual_income BETWEEN 300000 AND 600000 THEN '3L-6L'
# MAGIC     WHEN c.annual_income BETWEEN 600001 AND 1200000 THEN '6L-12L'
# MAGIC     ELSE '12L+'
# MAGIC   END AS income_segment,
# MAGIC   COUNT(*) AS total_loans,
# MAGIC   SUM(CASE WHEN l.loan_status = 'Defaulted' THEN 1 ELSE 0 END) AS defaulted_count,
# MAGIC   ROUND((SUM(CASE WHEN l.loan_status = 'Defaulted' THEN 1 ELSE 0 END) * 100.0) / COUNT(*), 2) AS default_rate_pct,
# MAGIC   SUM(CASE WHEN loan_status = 'Defaulted' THEN loan_amount ELSE 0 END) AS defaulted_value,
# MAGIC   RANK() OVER( 
# MAGIC   ORDER BY
# MAGIC   ROUND(SUM(CASE WHEN loan_status = 'Defaulted' THEN 1 ELSE 0 END)*100.0/COUNT(*), 2)DESC) AS risk_rank
# MAGIC FROM workspace.sap_main.loans l
# MAGIC JOIN workspace.sap_main.customers c ON l.customer_id = c.customer_id
# MAGIC GROUP BY c.employment_type, 
# MAGIC CASE 
# MAGIC WHEN c.annual_income <300000 THEN '<3L'
# MAGIC WHEN c.annual_income BETWEEN 300000 AND 600000 THEN '3L-6L'
# MAGIC WHEN c.annual_income BETWEEN 600001 AND 1200000 THEN '6L-12L'
# MAGIC ELSE '12L+'
# MAGIC END
# MAGIC ORDER BY risk_rank 
# MAGIC LIMIT 5;

# COMMAND ----------

# DBTITLE 1,Query 2E - Customer Risk Priority
# MAGIC %sql
# MAGIC SELECT 
# MAGIC   c.customer_id,
# MAGIC   c.full_name,
# MAGIC   c.age,
# MAGIC   c.cibil_score,
# MAGIC   c.employment_type,
# MAGIC   c.annual_income,
# MAGIC   COUNT(*) AS default_count,
# MAGIC   SUM(l.loan_amount) AS total_default_amount,
# MAGIC   CASE
# MAGIC   WHEN COUNT(*) >=2 AND SUM(l.loan_amount) >= 500000 AND c.cibil_score < 650 THEN 'TIER 1'
# MAGIC   WHEN COUNT(*) >=2 OR SUM(l.loan_amount)>=500000 THEN 'TIER 2'
# MAGIC   ELSE 'TIER 3'
# MAGIC   END AS risk_tier
# MAGIC FROM workspace.sap_main.loans l
# MAGIC JOIN workspace.sap_main.customers c ON l.customer_id = c.customer_id
# MAGIC WHERE loan_status = 'Defaulted'
# MAGIC GROUP BY c.customer_id,
# MAGIC c.full_name,
# MAGIC c.age,
# MAGIC c.cibil_score,
# MAGIC c.employment_type,
# MAGIC c.annual_income
# MAGIC HAVING default_count > 0
# MAGIC ORDER BY total_default_amount DESC, default_count DESC, c.cibil_score
# MAGIC LIMIT 50;
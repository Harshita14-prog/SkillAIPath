# Databricks notebook source
# DBTITLE 1,Portfolio Health Analysis
# MAGIC %md
# MAGIC # Investigation 1 Portfolio Health Analysis
# MAGIC
# MAGIC **Dataset:** `workspace.sap_dev.loans`

# COMMAND ----------

# DBTITLE 1,Data Check
# MAGIC %sql
# MAGIC -- Data validation check
# MAGIC SELECT 
# MAGIC   COUNT(*) AS total_loans,
# MAGIC   COUNT(DISTINCT loan_status) AS status_types,
# MAGIC   COUNT(DISTINCT customer_id) AS unique_customers
# MAGIC FROM workspace.sap_dev.loans;

# COMMAND ----------

# DBTITLE 1,Portfolio Status Distribution
# MAGIC %sql
# MAGIC -- Portfolio Status Distribution
# MAGIC
# MAGIC SELECT 
# MAGIC   loan_status,
# MAGIC   COUNT(*) AS total_loans,
# MAGIC   ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS portfolio_percentage,
# MAGIC   SUM(loan_amount) AS total_amount,
# MAGIC   ROUND(SUM(loan_amount) * 100.0 / SUM(SUM(loan_amount)) OVER (),2) AS value_percentage
# MAGIC FROM workspace.sap_dev.loans
# MAGIC GROUP BY loan_status
# MAGIC ORDER BY total_amount DESC;
# MAGIC

# COMMAND ----------



# COMMAND ----------

# DBTITLE 1,Portfolio Scale Metrics
# MAGIC %sql
# MAGIC -- Portfolio Scale Metrics
# MAGIC
# MAGIC SELECT 
# MAGIC   COUNT(DISTINCT customer_id) AS unique_customers,
# MAGIC   COUNT(*) AS total_loans,
# MAGIC   SUM(loan_amount) AS total_capital_deployed,
# MAGIC   ROUND(AVG(loan_amount),2) AS avg_ticket_sizes,
# MAGIC   ROUND(COUNT(*)*1.0/ COUNT(DISTINCT customer_id), 2) AS avg_loan_per_customer
# MAGIC FROM workspace.sap_dev.loans;
# MAGIC

# COMMAND ----------



# COMMAND ----------

# DBTITLE 1,Risk Concentration
# MAGIC %sql
# MAGIC -- Risk Concentration by Loan Size
# MAGIC
# MAGIC SELECT 
# MAGIC   CASE 
# MAGIC     WHEN loan_amount < 300000 THEN 'Small (<₹3L)'
# MAGIC     WHEN loan_amount BETWEEN 300000 AND 600000 THEN 'Medium (₹3L-₹6L)'
# MAGIC     ELSE 'Large (>₹6L)'
# MAGIC   END AS risk_band,
# MAGIC   COUNT(*) AS total_loans,
# MAGIC   SUM(CASE WHEN loan_status = 'Defaulted' THEN 1 ELSE 0 END) AS defaulted_count,
# MAGIC   SUM(CASE WHEN loan_status = 'Overdue' THEN 1 ELSE 0 END) AS overdue_count,
# MAGIC   SUM(CASE WHEN loan_status = 'Active' THEN 1 ELSE 0 END) AS active_count,
# MAGIC
# MAGIC   ROUND(SUM(CASE WHEN loan_status = 'Defaulted' THEN 1 ELSE 0 END) * 100.0/ COUNT(*),2) AS default_rate_pct
# MAGIC FROM workspace.sap_dev.loans
# MAGIC GROUP BY 
# MAGIC   CASE 
# MAGIC     WHEN loan_amount < 300000 THEN 'Small (<₹3L)'
# MAGIC     WHEN Loan_amount BETWEEN 300000 AND 600000 THEN 'Medium (₹3L-₹6L)'
# MAGIC     ELSE 'Large (>₹6L)'
# MAGIC   END
# MAGIC ORDER BY total_loans DESC;

# COMMAND ----------



# COMMAND ----------

# DBTITLE 1,Financial Impact
# MAGIC %sql
# MAGIC -- Financial Impact by Status
# MAGIC
# MAGIC SELECT 
# MAGIC   loan_status,
# MAGIC   SUM(loan_amount) AS total_amount
# MAGIC FROM workspace.sap_dev.loans
# MAGIC GROUP BY loan_status
# MAGIC ORDER BY total_amount DESC;
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC --Total At-Risk Capital
# MAGIC
# MAGIC SELECT
# MAGIC SUM(loan_amount) AS at_risk_capital
# MAGIC FROM workspace.sap_dev.loans
# MAGIC WHERE loan_status IN ('Defaulted', 'Overdue');

# COMMAND ----------

# DBTITLE 1,Executive Dashboard
# MAGIC %sql
# MAGIC -- Executive Dashboard
# MAGIC
# MAGIC WITH portfolio_metrics AS (
# MAGIC   SELECT 
# MAGIC     COUNT(*) AS total_loans,
# MAGIC     SUM(loan_amount) AS total_portfolio_value,
# MAGIC     SUM(CASE WHEN loan_status = 'Active' THEN 1 ELSE 0 END) AS active_count,
# MAGIC     SUM(CASE WHEN loan_status IN ('Defaulted','Overdue') THEN 1 ELSE 0 END) AS troubled_count,
# MAGIC     ROUND(SUM(CASE WHEN loan_status = 'Defaulted' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct,
# MAGIC     SUM(CASE WHEN loan_status IN ('Defaulted', 'Overdue') THEN loan_amount ELSE 0 END) AS at_risk_value_cr
# MAGIC   FROM workspace.sap_dev.loans
# MAGIC )
# MAGIC
# MAGIC SELECT 
# MAGIC   *,
# MAGIC   CASE 
# MAGIC     WHEN default_rate_pct < 5 THEN 'HEALTHY'
# MAGIC     WHEN default_rate_pct BETWEEN 5 AND 10 THEN 'MODERATE RISK'
# MAGIC     WHEN default_rate_pct BETWEEN 10 AND 15 THEN 'HIGH RISK'
# MAGIC     ELSE 'CRITICAL'
# MAGIC   END AS health_classification
# MAGIC FROM portfolio_metrics;
# MAGIC

# COMMAND ----------


CREATE OR REPLACE VIEW vw_segment_risk AS
SELECT risk_segment, COUNT(*) AS transactions, SUM(actual_class) AS frauds,
 AVG(actual_class::numeric) AS fraud_rate,
 SUM(CASE WHEN actual_class=1 THEN amount ELSE 0 END) AS fraud_loss,
 AVG(fraud_probability) AS mean_fraud_probability
FROM fraud_txn GROUP BY risk_segment;
CREATE OR REPLACE VIEW vw_hourly_risk AS
SELECT hour_of_day, COUNT(*) AS transactions, SUM(actual_class) AS frauds,
 AVG(actual_class::numeric) AS fraud_rate
FROM fraud_txn GROUP BY hour_of_day;

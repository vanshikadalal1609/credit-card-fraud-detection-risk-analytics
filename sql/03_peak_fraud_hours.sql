-- Descriptive hourly fraud-rate screening against the overall rate.
WITH overall AS (SELECT AVG(actual_class::numeric) AS p FROM fraud_txn),
hourly AS (SELECT hour_of_day, COUNT(*) AS n, AVG(actual_class::numeric) AS p_hour FROM fraud_txn GROUP BY hour_of_day)
SELECT h.hour_of_day, h.n, h.p_hour, o.p AS global_fraud_rate,
 (h.p_hour-o.p) / NULLIF(SQRT(o.p*(1-o.p)/h.n),0) AS z_score,
 CASE WHEN (h.p_hour-o.p) / NULLIF(SQRT(o.p*(1-o.p)/h.n),0) > 3.29 THEN TRUE ELSE FALSE END AS elevated_flag_approx
FROM hourly h CROSS JOIN overall o ORDER BY z_score DESC;
-- Screening approximation only; use formal multiple-comparison correction for significance claims.

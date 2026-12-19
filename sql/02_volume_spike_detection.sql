-- Current hourly volume compared with the preceding six observed hours.
WITH hourly AS (
 SELECT risk_segment, hour_index, COUNT(*) AS txn_count
 FROM fraud_txn GROUP BY risk_segment, hour_index
), baseline AS (
 SELECT *, AVG(txn_count) OVER (PARTITION BY risk_segment ORDER BY hour_index ROWS BETWEEN 6 PRECEDING AND 1 PRECEDING) AS prior_avg
 FROM hourly
)
SELECT risk_segment, hour_index, txn_count, prior_avg, txn_count / NULLIF(prior_avg,0) AS spike_ratio
FROM baseline WHERE prior_avg IS NOT NULL AND txn_count >= 1.5 * prior_avg
ORDER BY spike_ratio DESC;

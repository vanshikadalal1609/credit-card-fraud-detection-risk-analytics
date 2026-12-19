-- Rolling three-hour fraud rate by behavioural segment.
WITH hourly AS (
 SELECT risk_segment, hour_index, COUNT(*) AS txn_count, SUM(actual_class) AS fraud_count
 FROM fraud_txn GROUP BY risk_segment, hour_index
), rolling AS (
 SELECT risk_segment, hour_index, txn_count, fraud_count,
  SUM(fraud_count) OVER w AS frauds_3h,
  SUM(txn_count) OVER w AS txns_3h
 FROM hourly
 WINDOW w AS (PARTITION BY risk_segment ORDER BY hour_index ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)
)
SELECT *, frauds_3h::numeric / NULLIF(txns_3h,0) AS fraud_rate_3h
FROM rolling ORDER BY risk_segment, hour_index;

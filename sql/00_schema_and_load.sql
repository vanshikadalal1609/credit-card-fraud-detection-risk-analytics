-- PostgreSQL schema. Import transactions_scored.csv with a database client.
CREATE TABLE IF NOT EXISTS fraud_txn (
 txn_id BIGINT PRIMARY KEY, time_seconds DOUBLE PRECISION, amount NUMERIC(18,6),
 hour_index SMALLINT, hour_of_day SMALLINT, day_index SMALLINT, risk_segment VARCHAR(10),
 actual_class SMALLINT CHECK (actual_class IN (0,1)), fraud_probability DOUBLE PRECISION,
 risk_level VARCHAR(10), predicted_fraud SMALLINT CHECK (predicted_fraud IN (0,1))
);
CREATE INDEX IF NOT EXISTS idx_fraud_txn_hour ON fraud_txn(hour_index);
CREATE INDEX IF NOT EXISTS idx_fraud_txn_segment ON fraud_txn(risk_segment);
CREATE INDEX IF NOT EXISTS idx_fraud_txn_score ON fraud_txn(fraud_probability DESC);
-- Map CSV columns Time -> time_seconds, Amount -> amount, Class -> actual_class.

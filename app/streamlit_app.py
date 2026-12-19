from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Fraud Risk Command Center", page_icon="🛡️", layout="wide")
st.title("🛡️ Fraud Risk Command Center")
st.caption("Credit Card Fraud Detection & Predictive Risk Analytics | Educational prototype")

uploaded = st.sidebar.file_uploader("Upload transactions_scored.csv", type=["csv"])
default_path = Path(__file__).resolve().parents[1] / "data" / "processed" / "transactions_scored.csv"
if uploaded is not None:
    df = pd.read_csv(uploaded)
elif default_path.exists():
    df = pd.read_csv(default_path)
else:
    st.info("Upload the transactions_scored.csv exported by the Colab notebook to begin.")
    st.stop()

required = {"fraud_probability", "risk_level", "Amount", "Class", "Risk_Segment"}
missing = required - set(df.columns)
if missing:
    st.error(f"Missing required columns: {', '.join(sorted(missing))}")
    st.stop()
if not df["fraud_probability"].between(0, 1).all():
    st.error("fraud_probability must be between 0 and 1.")
    st.stop()
if not set(df["Class"].dropna().unique()).issubset({0, 1}):
    st.error("Class must contain only 0 (legitimate) and 1 (fraud).")
    st.stop()

# The exported file combines training OOF scores and untouched holdout scores.
# Keep these populations separate so dashboard metrics cannot silently mix them.
scope_options = ["Held-out test (evaluation)", "Training OOF (diagnostic)", "All scored transactions (exploration)"]
scope = st.sidebar.selectbox("Scoring population", scope_options, index=0)
source = df.get("score_source", pd.Series("unknown", index=df.index)).astype(str).str.lower()
if scope.startswith("Held-out"):
    mask = source.isin(["held_out_test", "held-out-test", "test"])
    if not mask.any():
        st.error("No held-out test rows found. Check the score_source column in the exported CSV.")
        st.stop()
elif scope.startswith("Training"):
    mask = source.isin(["oof_cv", "train_oof", "training_oof"])
    if not mask.any():
        st.error("No training OOF rows found. Check the score_source column in the exported CSV.")
        st.stop()
else:
    mask = pd.Series(True, index=df.index)

view = df.loc[mask].copy()
threshold = st.sidebar.slider("Fraud alert threshold", 0.01, 0.99, 0.50, 0.01)
view["alert"] = view["fraud_probability"] >= threshold
actual = view["Class"].eq(1)
tp = int((view["alert"] & actual).sum())
fp = int((view["alert"] & ~actual).sum())
fn = int((~view["alert"] & actual).sum())
precision = tp / (tp + fp) if tp + fp else 0.0
recall = tp / (tp + fn) if tp + fn else 0.0
f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

a, b, c, d, e = st.columns(5)
a.metric("Transactions", f"{len(view):,}")
b.metric("Alerts", f"{int(view['alert'].sum()):,}")
c.metric("Precision", f"{precision:.1%}")
d.metric("Fraud recall", f"{recall:.1%}")
e.metric("F1-score", f"{f1:.3f}")

if scope.startswith("Held-out"):
    st.success("Metrics below are calculated on the untouched held-out test population.")
elif scope.startswith("Training"):
    st.warning("Training out-of-fold diagnostic metrics. Do not present these as final test performance.")
else:
    st.warning("Exploratory combined view mixes training OOF and held-out test rows. Metrics here are descriptive, not an unbiased test estimate.")

st.caption(f"At threshold {threshold:.2f}: {tp:,} frauds caught, {fn:,} frauds missed and {fp:,} false-positive alerts.")

left, right = st.columns(2)
with left:
    st.subheader("Risk-band distribution")
    st.plotly_chart(px.histogram(view, x="risk_level", category_orders={"risk_level": ["Low", "Medium", "High"]}), use_container_width=True)
with right:
    st.subheader("Fraud probability distribution")
    st.plotly_chart(px.histogram(view, x="fraud_probability", nbins=40), use_container_width=True)

if "Hour_of_Day" in view.columns:
    st.subheader("Relative hour-of-day fraud rate")
    h = view.groupby("Hour_of_Day").agg(
        transactions=("Class", "size"), fraud_rate=("Class", "mean")
    ).reset_index()
    st.plotly_chart(px.line(h, x="Hour_of_Day", y="fraud_rate", markers=True,
                            hover_data=["transactions"]), use_container_width=True)
    st.caption("Hour of day is relative to capture start, not local wall-clock time.")

st.subheader("Behavioural risk segments")
segments = view.groupby("Risk_Segment").agg(
    transactions=("Class", "size"),
    frauds=("Class", "sum"),
    fraud_rate=("Class", "mean"),
    mean_probability=("fraud_probability", "mean"),
).reset_index().sort_values("fraud_rate", ascending=False)
st.dataframe(segments, use_container_width=True)

st.subheader("Transactions requiring review")
cols = [x for x in ["txn_id", "Amount", "fraud_probability", "risk_level",
                     "Risk_Segment", "Hour_of_Day", "Class", "score_source"] if x in view.columns]
alerts = view.loc[view["alert"], cols].sort_values("fraud_probability", ascending=False)
st.dataframe(alerts.head(100), use_container_width=True)
st.download_button("Download flagged transactions", alerts.to_csv(index=False),
                   "flagged_transactions.csv", "text/csv")

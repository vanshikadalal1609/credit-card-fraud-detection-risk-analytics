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
    st.info("Upload the transactions_scored.csv exported by Colab to begin.")
    st.stop()
required = {"fraud_probability", "risk_level", "Amount", "Class", "Risk_Segment"}
missing = required - set(df.columns)
if missing:
    st.error(f"Missing required columns: {', '.join(sorted(missing))}")
    st.stop()
threshold = st.sidebar.slider("Fraud alert threshold", 0.01, 0.99, 0.50, 0.01)
df["alert"] = df["fraud_probability"] >= threshold
actual = df["Class"].eq(1)
tp = int((df.alert & actual).sum()); fp = int((df.alert & ~actual).sum()); fn = int((~df.alert & actual).sum())
precision = tp / (tp + fp) if tp + fp else 0.0
recall = tp / (tp + fn) if tp + fn else 0.0
a,b,c,d = st.columns(4)
a.metric("Transactions", f"{len(df):,}"); b.metric("Alerts", f"{int(df.alert.sum()):,}")
c.metric("Precision", f"{precision:.1%}"); d.metric("Fraud recall", f"{recall:.1%}")
st.caption("These metrics describe the uploaded file. Use the notebook's untouched holdout metrics for unbiased evaluation.")
left,right = st.columns(2)
with left:
    st.subheader("Risk-band distribution")
    st.plotly_chart(px.histogram(df, x="risk_level", category_orders={"risk_level":["Low","Medium","High"]}), use_container_width=True)
with right:
    st.subheader("Fraud probability distribution")
    st.plotly_chart(px.histogram(df, x="fraud_probability", nbins=40), use_container_width=True)
if "Hour_of_Day" in df.columns:
    st.subheader("Relative hour-of-day fraud rate")
    h = df.groupby("Hour_of_Day").agg(transactions=("Class","size"), fraud_rate=("Class","mean")).reset_index()
    st.plotly_chart(px.line(h, x="Hour_of_Day", y="fraud_rate", markers=True, hover_data=["transactions"]), use_container_width=True)
    st.caption("Hour of day is relative to capture start, not local wall-clock time.")
st.subheader("Behavioural risk segments")
s = df.groupby("Risk_Segment").agg(transactions=("Class","size"), frauds=("Class","sum"), fraud_rate=("Class","mean"), mean_probability=("fraud_probability","mean")).reset_index().sort_values("fraud_rate", ascending=False)
st.dataframe(s, use_container_width=True)
st.subheader("Transactions requiring review")
cols = [x for x in ["txn_id","Amount","fraud_probability","risk_level","Risk_Segment","Hour_of_Day","Class"] if x in df.columns]
alerts = df.loc[df.alert, cols].sort_values("fraud_probability", ascending=False)
st.dataframe(alerts.head(100), use_container_width=True)
st.download_button("Download flagged transactions", alerts.to_csv(index=False), "flagged_transactions.csv", "text/csv")

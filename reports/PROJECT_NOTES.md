# Project execution notes

Run the Colab notebook before writing findings. Record the measured model comparison, selected threshold, confusion matrix, PR-AUC, ROC-AUC and top risk segments. Do not report example values as achieved results.

## Reconciliation checklist
- [ ] Raw row count and fraud count checked against source.
- [ ] Duplicate rows removed and count documented.
- [ ] Train/test split is stratified.
- [ ] Scaling and SMOTE are fitted only within training folds.
- [ ] Threshold selection uses training out-of-fold predictions only.
- [ ] Final metrics are measured on untouched holdout data.
- [ ] Streamlit and SQL use the same scored export.
- [ ] SQL counts reconcile with Python exports.

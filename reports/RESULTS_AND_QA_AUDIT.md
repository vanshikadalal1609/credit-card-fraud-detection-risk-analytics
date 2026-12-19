# Results and Independent QA Audit

## Evidence inspected
This audit was performed against the supplied `fraud-risk-analytics-results.zip`. It contains the cleaned transaction scoring export, data-quality audit, model metrics, cross-validation table, threshold scenarios, segment profile, statistical summary, and serialized model files.

## Data quality
- Raw dataset: 284,807 rows × 31 columns.
- Missing cells: 0.
- Exact duplicate rows: 1,081; removed before modelling.
- Cleaned dataset: 283,726 rows.
- Fraud cases after deduplication: 473 (0.1667%).
- Canonical dataset shape check: passed.

## Cross-validation model comparison
Five-fold stratified cross-validation on the training split selected Random Forest by mean average precision (PR-AUC).

| Model | Mean CV PR-AUC | Std CV PR-AUC | Mean CV Recall | Mean CV F1 |
|---|---:|---:|---:|---:|
| Random Forest | 0.853601 | 0.035280 | 0.820035 | 0.858294 |
| XGBoost | 0.843417 | 0.027248 | 0.825298 | 0.841953 |
| Logistic Regression | 0.756615 | 0.024010 | 0.862386 | 0.531904 |

Random Forest is the selected candidate under the declared PR-AUC selection rule. XGBoost has slightly higher mean CV recall, so it remains a meaningful challenger.

## Held-out test results
The independent test population contains 56,746 rows, including 95 fraud cases.

At threshold 0.50:
- Precision: 0.947368 (94.74%)
- Recall: 0.757895 (75.79%)
- F1: 0.842105
- ROC-AUC: 0.975085
- Average precision / PR-AUC: 0.820751
- Brier score: 0.00050825
- Alerts: 76; true fraud caught: 72; false positives: 4; fraud missed: 23.

The Brier score was independently recomputed from the `Held_Out_Test` rows in `transactions_scored.csv` and matches the value in `model_metrics.json`.

## Threshold discrepancy resolved
The two threshold result sets in `model_metrics.json` refer to different populations, not contradictory test results:

- `recommended_threshold_*` fields without the `test_` prefix describe the **training OOF** population used to choose the threshold. At threshold 0.60: 325 alerts, 305 frauds caught, 20 false positives, 73 frauds missed; precision 93.85%, recall 80.69%.
- `test_metrics_at_recommended_threshold` describes the **untouched held-out test** population at the locked 0.60 threshold: 74 alerts, 71 frauds caught, 3 false positives, 24 frauds missed; precision 95.95%, recall 74.74%.

This distinction should remain explicit in reports and dashboards. The selected threshold is based on training OOF predictions; the test result is the unbiased final estimate for that locked threshold.

## Leakage review
The inspected notebook code:
1. Splits the cleaned dataset before learned preprocessing.
2. Places imputation/scaling and SMOTE inside an imbalanced-learn pipeline.
3. Uses stratified CV on the training split.
4. Fits the selected pipeline on training data only before predicting the held-out test split.
5. Generates out-of-fold training probabilities for threshold selection, then applies the locked threshold once to the held-out test set.

This is a sound anti-leakage design for the supervised model workflow. The unsupervised MiniBatchKMeans segment model is fitted on the full cleaned population for descriptive segmentation; segment-level fraud rates are descriptive and must not be presented as independent predictive-test metrics.

## Dashboard correction
The dashboard previously combined training OOF and held-out test rows when computing precision and recall. That would produce a misleading mixed-population score. The GitHub dashboard has now been updated to separate:
- Held-out test (evaluation; default)
- Training OOF (diagnostic)
- All scored transactions (exploration only)

It also accepts the actual `score_source` values in the supplied export (`Held_Out_Test` and `OOF_CV`).

## Remaining limitations / release gates
- The supplied ZIP does not contain SHAP output artifacts. The notebook contains a bounded SHAP generation cell, but its successful execution is not yet evidenced by this results archive.
- The ZIP does not contain the executed notebook itself, so the audit is based on the notebook code currently available plus the result artifacts. Re-run/export the SHAP cell and retain its plot and importance CSV before claiming explainability is complete.
- The public dataset contains a short historical capture window and anonymised PCA features. It has no customer/card/merchant identifiers, so customer-level velocity or merchant identity insights cannot be claimed.
- Threshold selection is a modelling heuristic. Production use would require explicit fraud-loss and review-cost assumptions, calibration/stability monitoring, and out-of-time validation.

## Audit conclusion
The data-quality audit, cross-validation comparison, held-out model metrics, threshold accounting, and dashboard population handling are now documented. Random Forest is the current selected model based on mean CV PR-AUC. SHAP execution and full end-to-end dashboard runtime testing remain outstanding release gates.

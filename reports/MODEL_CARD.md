# Model Card — Credit Card Fraud Detection

## Status
Model training and evaluation artifacts were supplied and audited. Random Forest is selected by mean five-fold training cross-validation PR-AUC. SHAP execution remains an outstanding evidence item.

## Intended use
Educational and portfolio demonstration of binary transaction-fraud classification, threshold analysis, and risk prioritisation. It is not approved for live payment authorisation, customer blocking, or financial loss decisions.

## Data
- Source: Kaggle Credit Card Fraud Detection (MLG-ULB).
- Input: `creditcard.csv`.
- Target: `Class` (0 = legitimate, 1 = fraud).
- Inputs include anonymised PCA components V1–V28, elapsed `Time`, and `Amount`.
- Raw dataset: 284,807 rows × 31 columns; 0 missing cells; 1,081 exact duplicates removed.
- Cleaned dataset: 283,726 rows, including 473 frauds (0.1667%).
- No reliable customer, merchant, or cardholder identifier is present. Behavioural segments are not customer identities.

## Methodology
- Stratified train/test split before learned preprocessing and resampling.
- Imputation/scaling are fitted inside the training pipeline.
- SMOTE is applied only inside training folds using an imbalanced-learn pipeline.
- Candidate models: Logistic Regression, Random Forest, and XGBoost.
- Five-fold stratified cross-validation; selection by mean PR-AUC.
- Operating threshold selected from out-of-fold training predictions; held-out test reserved for final evaluation.

## Cross-validation results

| Model | Mean CV PR-AUC | Mean CV Recall | Mean CV F1 |
|---|---:|---:|---:|
| Random Forest | 0.853601 | 0.820035 | 0.858294 |
| XGBoost | 0.843417 | 0.825298 | 0.841953 |
| Logistic Regression | 0.756615 | 0.862386 | 0.531904 |

## Held-out test results
Test split: 56,746 transactions, including 95 frauds.

At threshold 0.50:
- Precision: 94.74%
- Recall: 75.79%
- F1: 0.8421
- ROC-AUC: 0.9751
- PR-AUC / average precision: 0.8208
- Brier score: 0.00050825
- 76 alerts: 72 frauds caught, 4 false positives, 23 frauds missed.

At the OOF-selected threshold 0.60 on the untouched test split:
- Precision: 95.95%
- Recall: 74.74%
- F1: 0.8402
- 74 alerts: 71 frauds caught, 3 false positives, 24 frauds missed.

The 0.60 threshold was selected using training OOF predictions under a recall-at-least-80% rule. Its training OOF performance (325 alerts, 305 frauds caught, 20 false positives, 73 missed) is not the held-out test result.

## Explainability
The notebook includes bounded-sample SHAP global feature importance. The supplied results archive did not contain the SHAP plot or importance CSV, so successful SHAP execution is not yet verified. SHAP values describe model behaviour, not causal effects or proof of fraud.

## Limitations and risks
- Historical anonymised data may not represent current fraud patterns or a production payment portfolio.
- Random stratified splitting does not establish future-time generalisation; chronological validation is a valuable next step.
- Synthetic oversampling can affect probability calibration. Probabilities are not calibrated financial-loss estimates without further validation.
- False positives can inconvenience legitimate customers; thresholds require operational cost and capacity analysis.
- No customer-level velocity or identity-based conclusions are possible.
- Behavioural clusters are descriptive and are fitted on the full cleaned population; segment fraud rates are exploratory, not independent predictive-test metrics.
- This model is a research/portfolio prototype, not a production fraud-control system.

## Reproducibility
Record notebook version, package versions, random seed, dataset provenance, and generated artifact checksums with the final submission.

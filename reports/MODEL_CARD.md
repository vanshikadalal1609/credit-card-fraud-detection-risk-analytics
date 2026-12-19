# Model Card — Credit Card Fraud Detection

## Status
This document is a reporting template until the Google Colab training run has completed and its generated metrics have been reviewed. Do not fill performance figures with estimates.

## Intended use
Educational and portfolio demonstration of binary transaction-fraud classification, threshold analysis, and risk prioritisation. It is not approved for live payment authorisation, customer blocking, or financial loss decisions.

## Data
- Source: Kaggle Credit Card Fraud Detection (MLG-ULB).
- Expected input: `creditcard.csv`.
- Target: `Class` (0 = legitimate, 1 = fraud).
- Inputs include anonymised PCA components V1–V28, elapsed `Time`, and `Amount`.
- The source contains no reliable customer, merchant, or cardholder identifier. Behavioural segments must not be interpreted as customer identities.

## Methodology
- Stratified train/test split before learned preprocessing and resampling.
- Median imputation and robust scaling are fitted within each training fold.
- SMOTE is applied only inside training folds using an imbalanced-learn pipeline.
- Candidate models: Logistic Regression, Random Forest, and XGBoost when available.
- Model selection uses mean cross-validation PR-AUC.
- Operating threshold is selected from out-of-fold training predictions; the held-out test set is reserved for final evaluation.

## Required evaluation
Populate this section only from generated notebook artifacts:
- Selected model:
- Held-out ROC-AUC:
- Held-out PR-AUC:
- Precision / recall / F1 at 0.50:
- Precision / recall / F1 at selected operating threshold:
- False positives and missed fraud at selected threshold:
- Brier score:

## Explainability
The notebook generates bounded-sample SHAP global feature importance. SHAP values describe model behaviour, not causal effects or proof that a transaction is fraudulent.

## Limitations and risks
- The dataset is historical and anonymised; it may not represent current fraud patterns or a production payment portfolio.
- Random stratified splitting does not establish future-time generalisation. A chronological validation study is a valuable next step.
- Synthetic oversampling can alter probability calibration; reported probabilities should not be treated as calibrated financial-loss probabilities without further calibration.
- False positives can inconvenience legitimate customers; thresholds require operational cost and capacity analysis.
- No customer-level velocity or identity-based conclusions are possible from this dataset.
- This model is a research/portfolio prototype, not a production fraud-control system.

## Reproducibility
Record the notebook version, package versions, random seed, dataset provenance, and generated artifact checksums with the final submission.

# ML Methodology and Architecture

This document describes the Machine Learning methodology behind the SkillNet IT Career Recommender system, focusing on the rigorous steps taken to ensure model correctness, prevent data leakage, and maintain absolute parity between training and production inference.

## 1. Dataset & Features
- **Dataset**: Provided externally during training.
- **Features**: The model relies on 17 specific technical and soft skill metrics (integers ranging 0-7) mapped exactly as:
  1. Database Fundamentals
  2. Computer Architecture
  3. Distributed Computing Systems
  4. Cyber Security
  5. Networking
  6. Software Development
  7. Programming Skills
  8. Project Management
  9. Computer Forensics Fundamentals
  10. Technical Communication
  11. AI ML
  12. Software Engineering
  13. Business Analysis
  14. Communication Skills
  15. Data Science
  16. Troubleshooting Skills
  17. Graphics Designing

## 2. Preprocessing & Split Strategy
- **Rare Class Removal**: Target classes with fewer than 2 samples are dropped to permit statistically valid stratified cross-validation.
- **Holdout Split**: The dataset is split (80% Train, 20% Holdout Test) using `StratifiedShuffleSplit` (via `train_test_split`) **before** any scaling or feature selection occurs. A fixed `random_state=42` is used.
- **Why**: Doing this guarantees that no information from the holdout test set leaks into the preprocessing algorithms.

## 3. Pipeline Architecture
To enforce identical preprocessing logic in both cross-validation and production inference, all steps are encapsulated in a single `sklearn.pipeline.Pipeline`:
1. **Feature Selection (`SelectKBest`)**: Uses `mutual_info_classif` to measure feature importance. Currently `k='all'` as the feature space is very small (17).
2. **Scaling (`StandardScaler`)**: Standardizes features by removing the mean and scaling to unit variance.
3. **Classifier (`VotingClassifier`)**: A soft-voting ensemble combining:
   - `RandomForestClassifier`
   - `XGBClassifier`
   - `SVC` (with `probability=True`)

## 4. Cross-Validation Strategy
- **Stratified 5-Fold CV**: Applied *exclusively* on the 80% training set.
- The CV iterator yields subsets of data to the `Pipeline`. Thus, the `StandardScaler` and `SelectKBest` are strictly fitted on the N-1 folds inside each CV split, proving a leakage-free estimate of generalization.

## 5. Final Evaluation
- The final `Pipeline` is trained on the entire 80% training set.
- Evaluated on the 20% untouched holdout test set.
- **Metrics**: 
  - Accuracy (Top 1)
  - F1 Score (Macro and Weighted)
  - Top-3 Accuracy (Crucial for the recommendation UI)
  - Top-5 Accuracy

## 6. Artifact Serialization
- The complete `Pipeline` object is serialized via `joblib` as `model/career_recommender_pipeline.joblib`.
- This ensures that the application simply loads a single artifact, providing raw Pandas DataFrames that exactly match the feature order. The Pipeline natively handles the transformation logic.
- A metadata JSON artifact (`model/metadata.json`) captures the feature schema, classes, training timestamp, and baseline holdout metrics.

## 7. Inference Flow
In production (`backend/run.py`), the inference follows a strict contract:
1. User skill inputs (0-7 scale) are extracted into an array.
2. An authoritative Pandas `DataFrame` is constructed using exactly the 17 `feature_names` used in training.
3. `pipeline.predict_proba()` is called on this DataFrame.
4. The top 3 ranked indices are retrieved, and probabilities are returned back to the user view.
*Note: Any silent fallbacks have been removed. If the pipeline encounters structurally invalid data, it fails explicitly, allowing proper debugging.*

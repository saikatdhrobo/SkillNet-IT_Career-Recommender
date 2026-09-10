# Model Card: SkillNet Career Recommender

## Model Details
- **Purpose**: To predict the most suitable IT career path based on a user's self-assessed skill proficiencies across 17 distinct IT domains.
- **Model Architecture**: Random Forest Classifier integrated into a `scikit-learn` Pipeline alongside `StandardScaler` and `SelectKBest`.
- **Training Strategy**: Supervised learning with 5-fold cross-validation. Hyperparameters were tuned using `RandomizedSearchCV`.

## Dataset
- **Features**: 17 continuous integer features representing skill proficiency (0 = Not Interested, 1 = Poor, 7 = Excellent).
  - Examples: `Database Fundamentals`, `Cyber Security`, `AI ML`, `Software Engineering`.
- **Target Variable**: 17 categorical IT roles.
  - Examples: `Data Scientist`, `Software Developer`, `Project Manager`, `Cyber Security Specialist`.
- **Preprocessing**: 
  - Standard scaling ensures uniform feature variance.
  - SelectKBest (k=14) ensures minor/noisy features do not skew the Random Forest trees.

## Evaluation Metrics (Phase 1 Benchmarks)
- **Accuracy**: 94.34% (on holdout test set)
- **Precision**: 94.34% (macro avg approx)
- **Recall**: 94.34% (macro avg approx)
- **F1-Score**: 94.33% (macro avg)
- **Data Leakage Check**: Zero leakage confirmed. Scalers and feature selectors are fitted exclusively on the training folds during cross-validation.

## Intended Use & Limitations
- **Intended Use**: This model is designed strictly for **educational decision-support**. It helps users, specifically students or entry-level professionals, map their current technical proficiencies to standard IT roles.
- **Inappropriate Use**: This model must **NOT** be used as a recruitment filter, applicant screening tool, or guarantee of employment success.
- **Limitations**: The model relies on deterministic survey answers. It does not account for soft-skill nuances, localized job market demands, salary expectations, or complex intersecting hybrid roles.

## Reproducibility
The pipeline is fully reproducible using the Phase 1 training script `training.py`. However, for production deployment, the fitted artifacts (`career_recommender_pipeline.joblib` and `label_encoder.pkl`) are serialized and loaded statically.

## Bias and Fairness Considerations
The original training dataset maps explicit skills strictly to job titles without demographic, geographic, or socioeconomic features, mitigating direct discriminatory bias. However, underlying bias may exist in the assumed prerequisites for specific roles (e.g., assuming project managers require low technical proficiency). The system supplements the ML probabilities with explicit heuristic Readiness Scores to provide transparent matching criteria.

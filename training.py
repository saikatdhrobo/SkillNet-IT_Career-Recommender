# ============================================
# RandomForest, XGBoost, SVM, and Voting Ensemble with Stratified K-Fold CV
# ============================================

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import (
    accuracy_score, f1_score, precision_score, recall_score,
    roc_auc_score, average_precision_score, classification_report,
    confusion_matrix, roc_curve, auc, precision_recall_curve
)
from sklearn.preprocessing import LabelEncoder, StandardScaler, label_binarize
from sklearn.feature_selection import SelectKBest, mutual_info_classif
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from xgboost import XGBClassifier
from sklearn.svm import SVC

# -----------------------------
# Load dataset
# -----------------------------
df = pd.read_csv("clean_dataset.csv", header=None)   # Upload dataset to Colab first
X = df.iloc[:, :-1]
y = df.iloc[:, -1]

# Clean numeric values
X = X.apply(pd.to_numeric, errors='coerce').fillna(0)

# Encode labels
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

# Remove rare classes (<2 samples)
class_counts = pd.Series(y_encoded).value_counts()
valid_classes = class_counts[class_counts >= 2].index
mask = pd.Series(y_encoded).isin(valid_classes)
X_filtered = X[mask]
filtered_labels = label_encoder.inverse_transform(y_encoded[mask])

label_encoder_filtered = LabelEncoder()
y_filtered = label_encoder_filtered.fit_transform(filtered_labels)
filtered_class_names = label_encoder_filtered.classes_
n_classes = len(filtered_class_names)

# Feature selection & scaling
selector = SelectKBest(mutual_info_classif, k='all')
X_selected = selector.fit_transform(X_filtered, y_filtered)

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_selected)

# -----------------------------
# Define models
# -----------------------------
models = {
    "RandomForest": RandomForestClassifier(n_estimators=50, max_depth=10, min_samples_split=2, random_state=42),
    "XGBoost": XGBClassifier(n_estimators=50, learning_rate=0.1, max_depth=3,
                             use_label_encoder=False, eval_metric='logloss'),
    "SVM": SVC(C=1, kernel='rbf', probability=True),
}

# Voting Ensemble
voting = VotingClassifier(
    estimators=[('rf', models["RandomForest"]), ('xgb', models["XGBoost"]), ('svm', models["SVM"])],
    voting='soft'
)
models["VotingEnsemble"] = voting

# -----------------------------
# Stratified K-Fold CV
# -----------------------------
kf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

results = {name: { "Accuracy": [], "F1": [], "Precision": [], "Recall": [], "ROC AUC": [], "PR AUC": [] }
           for name in models.keys()}

fold = 1
for train_idx, test_idx in kf.split(X_scaled, y_filtered):
    X_train, X_test = X_scaled[train_idx], X_scaled[test_idx]
    y_train, y_test = y_filtered[train_idx], y_filtered[test_idx]
    y_test_bin = label_binarize(y_test, classes=np.arange(n_classes))

    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_proba = model.predict_proba(X_test)

        results[name]["Accuracy"].append(accuracy_score(y_test, y_pred))
        results[name]["F1"].append(f1_score(y_test, y_pred, average='weighted'))
        results[name]["Precision"].append(precision_score(y_test, y_pred, average='weighted', zero_division=0))
        results[name]["Recall"].append(recall_score(y_test, y_pred, average='weighted'))
        results[name]["ROC AUC"].append(roc_auc_score(y_test_bin, y_proba, average='weighted', multi_class='ovr'))
        results[name]["PR AUC"].append(average_precision_score(y_test_bin, y_proba, average='weighted'))

    print(f"=== Fold {fold} Completed ===")
    fold += 1

# -----------------------------
# Average metrics for each model
# -----------------------------
print("\n=== Average CV Metrics (5-Fold) ===")
for name in models.keys():
    print(f"\nModel: {name}")
    for metric, values in results[name].items():
        print(f"{metric}: {np.mean(values):.4f} ± {np.std(values):.4f}")

# -----------------------------
# Final fold detailed report (Voting Ensemble)
# -----------------------------
print("\n=== Final Fold Classification Report (Voting Ensemble) ===")
print(classification_report(y_test, y_pred, target_names=filtered_class_names, zero_division=0))

# Confusion Matrix
cm = confusion_matrix(y_test, y_pred)
plt.figure(figsize=(12, 10))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=filtered_class_names, yticklabels=filtered_class_names)
plt.title("Confusion Matrix - Voting Ensemble (Final Fold)")
plt.show()

# Normalized confusion matrix
cm_norm = cm.astype('float') / cm.sum(axis=1, keepdims=True)
plt.figure(figsize=(12, 10))
sns.heatmap(cm_norm, annot=True, fmt=".2f", cmap="Greens",
            xticklabels=filtered_class_names, yticklabels=filtered_class_names, vmin=0, vmax=1)
plt.title("Normalized Confusion Matrix - Voting Ensemble (Final Fold)")
plt.show()

# ROC Curve
plt.figure(figsize=(10, 8))
for i in range(n_classes):
    fpr, tpr, _ = roc_curve(y_test_bin[:, i], y_proba[:, i])
    plt.plot(fpr, tpr, label=f"{filtered_class_names[i]} (AUC={auc(fpr, tpr):.2f})")
plt.plot([0, 1], [0, 1], 'k--')
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("ROC Curve - Voting Ensemble (Final Fold)")
plt.legend()
plt.show()

# Precision-Recall Curve
plt.figure(figsize=(10, 8))
for i in range(n_classes):
    precision_vals, recall_vals, _ = precision_recall_curve(y_test_bin[:, i], y_proba[:, i])
    plt.plot(recall_vals, precision_vals,
             label=f"{filtered_class_names[i]} (AP={average_precision_score(y_test_bin[:, i], y_proba[:, i]):.2f})")
plt.xlabel("Recall")
plt.ylabel("Precision")
plt.title("Precision-Recall Curve - Voting Ensemble (Final Fold)")
plt.legend()
plt.show()

# -----------------------------
# Save final model and preprocessors
# -----------------------------
os.makedirs("model", exist_ok=True)

# Retrain Voting Ensemble on the full dataset
final_model = models["VotingEnsemble"]
final_model.fit(X_scaled, y_filtered)

joblib.dump(final_model, "model/job_recommendation_model.pkl")
joblib.dump(scaler, "model/scaler.pkl")
joblib.dump(label_encoder_filtered, "model/label_encoder.pkl")

print("\n✅ Final Voting Ensemble model, scaler, and label encoder saved in 'model/' folder.")

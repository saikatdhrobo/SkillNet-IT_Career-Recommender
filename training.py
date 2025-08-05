import pandas as pd
import numpy as np
import os
import joblib
import json

from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import (
    accuracy_score, f1_score, precision_score, recall_score,
    roc_auc_score, average_precision_score, classification_report, confusion_matrix
)
from sklearn.preprocessing import LabelEncoder, StandardScaler, label_binarize
from sklearn.feature_selection import SelectKBest, mutual_info_classif
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from xgboost import XGBClassifier
from sklearn.svm import SVC

# Load dataset
df = pd.read_csv("noisy_dataset.csv", header=None)
X = df.iloc[:, :-1]
y = df.iloc[:, -1]

# Clean data
X = X.apply(pd.to_numeric, errors='coerce').fillna(0)

# Encode original labels
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

# Remove rare classes (fewer than 2 samples)
class_counts = pd.Series(y_encoded).value_counts()
valid_classes = class_counts[class_counts >= 2].index
mask = pd.Series(y_encoded).isin(valid_classes)
X_filtered = X[mask]

# Re-label after filtering to fix non-contiguous class issue (especially for XGBoost)
filtered_labels = label_encoder.inverse_transform(y_encoded[mask])
label_encoder_filtered = LabelEncoder()
y_filtered = label_encoder_filtered.fit_transform(filtered_labels)
filtered_class_names = label_encoder_filtered.classes_

print("Final Classes Used:", list(filtered_class_names))

# Feature selection
selector = SelectKBest(mutual_info_classif, k='all')
X_selected = selector.fit_transform(X_filtered, y_filtered)

# Scaling
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_selected)

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y_filtered, test_size=0.2, random_state=42, stratify=y_filtered
)

# Define models and hyperparameters
models = {
    "RandomForest": {
        "model": RandomForestClassifier(random_state=42),
        "params": {
            'n_estimators': [50],
            'max_depth': [10],
            'min_samples_split': [2]
        }
    },
    "XGBoost": {
        "model": XGBClassifier(use_label_encoder=False, eval_metric='logloss'),
        "params": {
            'n_estimators': [50],
            'learning_rate': [0.1],
            'max_depth': [3]
        }
    },
    "SVM": {
        "model": SVC(probability=True),
        "params": {
            'C': [1],
            'kernel': ['rbf']
        }
    }
}

# Train models
results = {}
for name, config in models.items():
    print(f"\nTraining: {name}")
    grid = GridSearchCV(config["model"], config["params"], cv=3, scoring='accuracy', n_jobs=-1)
    grid.fit(X_train, y_train)
    best_model = grid.best_estimator_
    results[name] = best_model

    y_pred = best_model.predict(X_test)
    print(f"{name} Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print(f"{name} F1 Score: {f1_score(y_test, y_pred, average='weighted'):.4f}")
    print(classification_report(y_test, y_pred, target_names=filtered_class_names))

# Create voting ensemble
voting = VotingClassifier(
    estimators=[
        ('rf', results['RandomForest']),
        ('xgb', results['XGBoost']),
        ('svm', results['SVM'])
    ],
    voting='soft'
)
voting.fit(X_train, y_train)

# Evaluate ensemble
y_pred = voting.predict(X_test)
y_proba = voting.predict_proba(X_test)

print("\nVoting Classifier Evaluation:")
print("Accuracy:", accuracy_score(y_test, y_pred))
print("F1 Score:", f1_score(y_test, y_pred, average='weighted'))
print("Precision:", precision_score(y_test, y_pred, average='weighted'))
print("Recall:", recall_score(y_test, y_pred, average='weighted'))

# Multi-class AUC
y_test_bin = label_binarize(y_test, classes=np.unique(y_filtered))
roc_auc = roc_auc_score(y_test_bin, y_proba, average='weighted', multi_class='ovr')
pr_auc = average_precision_score(y_test_bin, y_proba, average='weighted')

print("ROC AUC:", roc_auc)
print("PR AUC:", pr_auc)
print("Confusion Matrix:")
print(confusion_matrix(y_test, y_pred))
print(classification_report(y_test, y_pred, target_names=filtered_class_names))

# Save all model artifacts
os.makedirs("model", exist_ok=True)
joblib.dump(voting, 'model/job_recommendation_model.pkl')
joblib.dump(scaler, 'model/scaler.pkl')
joblib.dump(selector, 'model/selector.pkl')
joblib.dump(label_encoder_filtered, 'model/label_encoder.pkl')

# Save class names to JSON
with open("model/filtered_classes.json", "w") as f:
    json.dump(list(filtered_class_names), f)

print("\nAll artifacts saved in 'model/' directory.")

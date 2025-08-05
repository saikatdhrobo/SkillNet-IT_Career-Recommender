import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score, average_precision_score, roc_curve, precision_recall_curve
from sklearn.preprocessing import LabelEncoder, StandardScaler, label_binarize
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from xgboost import XGBClassifier
from sklearn.svm import SVC
from sklearn.feature_selection import SelectKBest, mutual_info_classif
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

df = pd.read_csv("noisy_dataset.csv", header=None)
X = df.iloc[:, :-1]
y = df.iloc[:, -1]

X = X.apply(pd.to_numeric, errors='coerce').fillna(0)

le = LabelEncoder()
y_encoded = le.fit_transform(y)

class_counts = pd.Series(y_encoded).value_counts()
valid_classes = class_counts[class_counts >= 2].index
mask = pd.Series(y_encoded).isin(valid_classes)
X_filtered = X[mask]
y_filtered = y_encoded[mask]

le_final = LabelEncoder()
y_reindexed = le_final.fit_transform(y_filtered)

selector = SelectKBest(mutual_info_classif, k='all')
X_selected = selector.fit_transform(X_filtered, y_reindexed)

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_selected)

models = {
    "RandomForest": {
        "model": RandomForestClassifier(random_state=42),
        "params": {
            'n_estimators': [50, 100],
            'max_depth': [None, 10, 20],
            'min_samples_split': [2, 5]
        }
    },
    "XGBoost": {
        "model": XGBClassifier(use_label_encoder=False, eval_metric='logloss'),
        "params": {
            'n_estimators': [50, 100],
            'learning_rate': [0.01, 0.1],
            'max_depth': [3, 6]
        }
    },
    "SVM": {
        "model": SVC(probability=True),
        "params": {
            'C': [0.1, 1, 10],
            'kernel': ['linear', 'rbf']
        }
    }
}

for name, config in models.items():
    if name == 'SVM':
        scores = cross_val_score(config["model"], X_scaled, y_reindexed, cv=5, scoring='accuracy', n_jobs=-1)
    else:
        scores = cross_val_score(config["model"], X_selected, y_reindexed, cv=5, scoring='accuracy', n_jobs=-1)
    print(f"{name} Cross-Val Mean Accuracy: {scores.mean() * 100:.2f}%")
    print(f"{name} Cross-Val Std Dev: {scores.std() * 100:.2f}%")

X_train_raw, X_test_raw, y_train, y_test = train_test_split(
    X_selected, y_reindexed, test_size=0.2, random_state=42, stratify=y_reindexed
)

X_train_scaled = scaler.fit_transform(X_train_raw)
X_test_scaled = scaler.transform(X_test_raw)

results = {}

for name, config in models.items():
    X_train = X_train_scaled if name == 'SVM' else X_train_raw
    X_test = X_test_scaled if name == 'SVM' else X_test_raw

    grid = GridSearchCV(config["model"], config["params"], cv=3, scoring='accuracy', n_jobs=-1)
    grid.fit(X_train, y_train)

    best_model = grid.best_estimator_
    y_pred = best_model.predict(X_test)
    y_proba = best_model.predict_proba(X_test)

    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='weighted')
    prec = precision_score(y_test, y_pred, average='weighted')
    rec = recall_score(y_test, y_pred, average='weighted')

    if len(le_final.classes_) == 2:
        roc_auc = roc_auc_score(y_test, y_proba[:, 1])
        pr_auc = average_precision_score(y_test, y_proba[:, 1])
    else:
        y_test_bin = label_binarize(y_test, classes=range(len(le_final.classes_)))
        roc_auc = roc_auc_score(y_test_bin, y_proba, average='weighted', multi_class='ovr')
        pr_auc = average_precision_score(y_test_bin, y_proba, average='weighted')

    print(f"\n{name} Best Params: {grid.best_params_}")
    print(f"{name} Accuracy: {acc * 100:.2f}%")
    print(f"{name} F1 Score: {f1:.4f}")
    print(f"{name} Precision: {prec:.4f}")
    print(f"{name} Recall: {rec:.4f}")
    print(f"{name} ROC AUC: {roc_auc:.4f}")
    print(f"{name} PR AUC: {pr_auc:.4f}")
    print(classification_report(y_test, y_pred, target_names=[str(cls) for cls in le_final.classes_], zero_division=0))

    results[name] = {
        "model": best_model,
        "accuracy": acc,
        "f1": f1,
        "precision": prec,
        "recall": rec,
        "roc_auc": roc_auc,
        "pr_auc": pr_auc,
        "y_pred": y_pred
    }

voting = VotingClassifier(
    estimators=[
        ('rf', results['RandomForest']['model']),
        ('xgb', results['XGBoost']['model']),
        ('svm', results['SVM']['model'])
    ],
    voting='soft'
)

voting.fit(X_train_scaled, y_train)
y_ensemble = voting.predict(X_test_scaled)
y_ensemble_proba = voting.predict_proba(X_test_scaled)

acc = accuracy_score(y_test, y_ensemble)
f1 = f1_score(y_test, y_ensemble, average='weighted')
prec = precision_score(y_test, y_ensemble, average='weighted')
rec = recall_score(y_test, y_ensemble, average='weighted')

if len(le_final.classes_) == 2:
    roc_auc = roc_auc_score(y_test, y_ensemble_proba[:, 1])
    pr_auc = average_precision_score(y_test, y_ensemble_proba[:, 1])
else:
    y_test_bin = label_binarize(y_test, classes=range(len(le_final.classes_)))
    roc_auc = roc_auc_score(y_test_bin, y_ensemble_proba, average='weighted', multi_class='ovr')
    pr_auc = average_precision_score(y_test_bin, y_ensemble_proba, average='weighted')

print("\nEnsemble Model Report:")
print(f"Accuracy: {acc * 100:.2f}%")
print(f"F1 Score: {f1:.4f}")
print(f"Precision: {prec:.4f}")
print(f"Recall: {rec:.4f}")
print(f"ROC AUC: {roc_auc:.4f}")
print(f"PR AUC: {pr_auc:.4f}")

print(classification_report(y_test, y_ensemble, target_names=[str(cls) for cls in le_final.classes_], zero_division=0))

cm = confusion_matrix(y_test, y_ensemble)
print("Ensemble Confusion Matrix:")
print(cm)

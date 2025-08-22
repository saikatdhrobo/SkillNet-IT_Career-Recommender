import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import label_binarize
from sklearn.metrics import (
    accuracy_score, f1_score, precision_score, recall_score,
    roc_auc_score, roc_curve, auc, precision_recall_curve, average_precision_score
)
import joblib

# --- Load data & artifacts ---
df = pd.read_csv("noisy_dataset.csv")
X = df.drop("Role", axis=1).values
y_text = df["Role"].values
le = joblib.load("model/label_encoder.pkl")
scaler = joblib.load("model/scaler.pkl")
model = joblib.load("model/job_recommendation_model.pkl")

y = le.transform(y_text)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

X_train_s = scaler.transform(X_train)
X_test_s = scaler.transform(X_test)

# --- Predict ---
y_pred_train = model.predict(X_train_s)
y_pred_test = model.predict(X_test_s)

if hasattr(model, "predict_proba"):
    y_proba_test = model.predict_proba(X_test_s)
else:
    z = model.decision_function(X_test_s)
    z -= z.max(axis=1, keepdims=True)
    y_proba_test = np.exp(z) / np.exp(z).sum(axis=1, keepdims=True)

# --- Scalar metrics ---
train_acc = accuracy_score(y_train, y_pred_train)
val_acc = accuracy_score(y_test, y_pred_test)
f1_w = f1_score(y_test, y_pred_test, average="weighted")
prec_w = precision_score(y_test, y_pred_test, average="weighted", zero_division=0)
rec_w = recall_score(y_test, y_pred_test, average="weighted")

y_test_bin = label_binarize(y_test, classes=np.arange(len(le.classes_)))
roc_auc_w = roc_auc_score(y_test_bin, y_proba_test, average="weighted", multi_class="ovr")
pr_auc_w = average_precision_score(y_test_bin, y_proba_test, average="weighted")

metrics = {
    "Training Accuracy": train_acc,
    "Validation Accuracy": val_acc,
    "F1-Score (Weighted)": f1_w,
    "Precision (Weighted)": prec_w,
    "Recall (Weighted)": rec_w,
    "ROC AUC (Weighted OvR)": roc_auc_w,
    "PR AUC (Weighted)": pr_auc_w,
}
pd.Series(metrics).to_csv("metrics_summary.csv", header=False)

# --- Bar figure of metrics with different colors ---
names = list(metrics.keys())
vals = [metrics[k] for k in names]
colors = ["#4CAF50", "#FF9800", "#2196F3", "#9C27B0", "#FFC107", "#00BCD4", "#E91E63"]

plt.figure(figsize=(10, 5))
bars = plt.bar(range(len(names)), vals, color=colors)
plt.ylim(0, 1.0)
plt.xticks(range(len(names)), names, rotation=30, ha="right")
plt.ylabel("Score")
plt.title("Model Performance Summary")
for b, v in zip(bars, vals):
    plt.text(b.get_x()+b.get_width()/2, v+0.015, f"{v:.3f}", ha="center", va="bottom", fontsize=9)
plt.tight_layout()
plt.savefig("figure_metrics_bar.png", dpi=300)
plt.show()

# --- Macro-averaged ROC curve ---
fpr = dict(); tpr = dict(); roc_auc = dict()
for i in range(y_test_bin.shape[1]):
    fpr[i], tpr[i], _ = roc_curve(y_test_bin[:, i], y_proba_test[:, i])
    roc_auc[i] = auc(fpr[i], tpr[i])
all_fpr = np.unique(np.concatenate([fpr[i] for i in fpr]))
mean_tpr = np.zeros_like(all_fpr)
for i in fpr:
    mean_tpr += np.interp(all_fpr, fpr[i], tpr[i])
mean_tpr /= y_test_bin.shape[1]
roc_auc_macro = auc(all_fpr, mean_tpr)

plt.figure(figsize=(6, 6))
plt.plot(all_fpr, mean_tpr, lw=2, label=f"Macro ROC (AUC={roc_auc_macro:.3f})")
plt.plot([0, 1], [0, 1], lw=1, linestyle="--")
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("ROC Curve (Macro-Average OvR)")
plt.legend()
plt.tight_layout()
plt.savefig("figure_roc_macro.png", dpi=300)
plt.show()

# --- Macro-averaged Precision–Recall curve ---
precision = dict(); recall = dict(); pr_auc = dict()
all_recalls = np.linspace(0, 1, 1000)
mean_precision = np.zeros_like(all_recalls)
for i in range(y_test_bin.shape[1]):
    precision[i], recall[i], _ = precision_recall_curve(y_test_bin[:, i], y_proba_test[:, i])
    pr_auc[i] = auc(recall[i], precision[i])
    mean_precision += np.interp(all_recalls, recall[i][::-1], precision[i][::-1])
mean_precision /= y_test_bin.shape[1]
pr_auc_macro = auc(all_recalls, mean_precision)

plt.figure(figsize=(6, 6))
plt.plot(all_recalls, mean_precision, lw=2, label=f"Macro PR (AUC={pr_auc_macro:.3f})")
plt.xlabel("Recall")
plt.ylabel("Precision")
plt.title("Precision–Recall Curve (Macro-Average OvR)")
plt.legend()
plt.tight_layout()
plt.savefig("figure_pr_macro.png", dpi=300)
plt.show()

print("Saved: metrics_summary.csv, figure_metrics_bar.png, figure_roc_macro.png, figure_pr_macro.png")

import os
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
from datetime import datetime

from sklearn.model_selection import StratifiedKFold, train_test_split, cross_validate
from sklearn.metrics import (
    accuracy_score, f1_score, precision_score, recall_score,
    classification_report, confusion_matrix
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.feature_selection import SelectKBest, mutual_info_classif
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from xgboost import XGBClassifier
from sklearn.svm import SVC

import argparse

# Set explicit random seed for reproducibility
np.random.seed(42)

def main():
    parser = argparse.ArgumentParser(description="Train the SkillNet Career Recommender ML Pipeline.")
    parser.add_argument('--dataset', type=str, required=True, 
                        help="Path to the training dataset CSV. For reproducibility, provide the curated career dataset.")
    args = parser.parse_args()

    print("=== Loading Dataset ===")
    if not os.path.exists(args.dataset):
        raise FileNotFoundError(
            f"Dataset not found at {args.dataset}. "
            "Please provide a valid training dataset. If you do not have the original dataset, "
            "you must curate or download a skill-to-career mapping dataset that aligns with the feature names."
        )
    df = pd.read_csv(args.dataset, header=None)
    
    # Authoritative feature list corresponding precisely to training and inference order
    feature_names = [
        'Database Fundamentals', 'Computer Architecture', 'Distributed Computing Systems',
        'Cyber Security', 'Networking', 'Software Development', 'Programming Skills',
        'Project Management', 'Computer Forensics Fundamentals', 'Technical Communication',
        'AI ML', 'Software Engineering', 'Business Analysis', 'Communication Skills',
        'Data Science', 'Troubleshooting Skills', 'Graphics Designing'
    ]
    
    X = df.iloc[:, :-1]
    y = df.iloc[:, -1]
    
    # Force alignment with authoritative feature names
    X.columns = feature_names
    
    # Clean numeric values
    X = X.apply(pd.to_numeric, errors='coerce').fillna(0)
    
    # Encode labels
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)
    
    # Remove rare classes (<2 samples) to permit Stratified split
    class_counts = pd.Series(y_encoded).value_counts()
    valid_classes = class_counts[class_counts >= 2].index
    mask = pd.Series(y_encoded).isin(valid_classes)
    
    X_filtered = X[mask]
    filtered_labels = label_encoder.inverse_transform(y_encoded[mask])
    
    label_encoder_filtered = LabelEncoder()
    y_filtered = label_encoder_filtered.fit_transform(filtered_labels)
    filtered_class_names = label_encoder_filtered.classes_
    n_classes = len(filtered_class_names)
    
    print(f"Dataset shape after filtering rare classes: X={X_filtered.shape}, y={y_filtered.shape}")
    
    print("\n=== Train/Test Split ===")
    # Create an untouched holdout test set before ANY preprocessing/selection
    X_train, X_test, y_train, y_test = train_test_split(
        X_filtered, y_filtered, test_size=0.2, stratify=y_filtered, random_state=42
    )
    print(f"Training set: {X_train.shape}")
    print(f"Holdout Test set: {X_test.shape}")
    
    print("\n=== Defining ML Pipeline ===")
    # Define models
    rf = RandomForestClassifier(n_estimators=50, max_depth=10, min_samples_split=2, random_state=42)
    xgb = XGBClassifier(n_estimators=50, learning_rate=0.1, max_depth=3,
                        eval_metric='logloss', random_state=42)
    svm = SVC(C=1, kernel='rbf', probability=True, random_state=42)
    
    voting = VotingClassifier(
        estimators=[('rf', rf), ('xgb', xgb), ('svm', svm)],
        voting='soft'
    )
    
    # Unified Pipeline encapsulating selection, scaling, and the classifier
    # This guarantees identical preprocessing in cross-validation and production inference
    pipeline = Pipeline([
        ('selector', SelectKBest(score_func=mutual_info_classif, k='all')),
        ('scaler', StandardScaler()),
        ('classifier', voting)
    ])
    
    print("\n=== Cross-Validation on Training Data ===")
    # Stratified K-Fold CV applied *only* to the training set 
    # and *through* the Pipeline to prevent data leakage
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_results = cross_validate(
        pipeline, X_train, y_train, cv=cv,
        scoring={'accuracy': 'accuracy', 'f1_macro': 'f1_macro'},
        n_jobs=-1
    )
    print(f"CV Accuracy (Train): {np.mean(cv_results['test_accuracy']):.4f} ± {np.std(cv_results['test_accuracy']):.4f}")
    print(f"CV F1 Macro (Train): {np.mean(cv_results['test_f1_macro']):.4f} ± {np.std(cv_results['test_f1_macro']):.4f}")
    
    print("\n=== Final Pipeline Training ===")
    # Fit the complete pipeline on the entire training set
    pipeline.fit(X_train, y_train)
    
    print("\n=== Untouched Test Set Evaluation ===")
    # Evaluate strictly on the untouched test set
    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)
    
    accuracy = accuracy_score(y_test, y_pred)
    f1_macro = f1_score(y_test, y_pred, average='macro')
    f1_weighted = f1_score(y_test, y_pred, average='weighted')
    
    # Calculate Top-3 and Top-5 accuracy matching the UI logic
    top3_correct = 0
    top5_correct = 0
    for i in range(len(y_test)):
        true_class = y_test[i]
        top5_preds = np.argsort(y_proba[i])[::-1][:5]
        top3_preds = top5_preds[:3]
        if true_class in top3_preds:
            top3_correct += 1
        if true_class in top5_preds:
            top5_correct += 1
            
    top3_accuracy = top3_correct / len(y_test)
    top5_accuracy = top5_correct / len(y_test)
    
    print(f"Test Accuracy:       {accuracy:.4f}")
    print(f"Test F1 (Macro):     {f1_macro:.4f}")
    print(f"Test F1 (Weighted):  {f1_weighted:.4f}")
    print(f"Test Top-3 Accuracy: {top3_accuracy:.4f}")
    print(f"Test Top-5 Accuracy: {top5_accuracy:.4f}")
    
    print("\n=== Classification Report (Holdout Test) ===")
    print(classification_report(y_test, y_pred, target_names=filtered_class_names, zero_division=0))
    
    # Ensure model dir exists
    os.makedirs("model", exist_ok=True)
    
    print("\n=== Saving Pipeline & Metadata ===")
    # Serialize the single complete pipeline object instead of separate parts
    joblib.dump(pipeline, "model/career_recommender_pipeline.joblib")
    joblib.dump(label_encoder_filtered, "model/label_encoder.pkl")
    
    metadata = {
        "model_version": "1.0",
        "training_timestamp": datetime.now().isoformat(),
        "feature_names": feature_names,
        "target_classes": filtered_class_names.tolist(),
        "evaluation_metrics": {
            "accuracy": accuracy,
            "f1_macro": f1_macro,
            "f1_weighted": f1_weighted,
            "top3_accuracy": top3_accuracy,
            "top5_accuracy": top5_accuracy
        }
    }
    
    with open("model/metadata.json", "w") as f:
        json.dump(metadata, f, indent=4)
        
    print("Successfully saved model/career_recommender_pipeline.joblib, model/label_encoder.pkl, and model/metadata.json")

if __name__ == "__main__":
    main()

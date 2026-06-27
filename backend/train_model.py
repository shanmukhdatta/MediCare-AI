"""
train_model.py

Trains the disease-prediction model used by the Medicine Recommendation System
backend, and saves all artifacts needed at inference time:

    app/models/best_model.pkl        - trained classifier
    app/models/label_encoder.pkl     - maps predicted ints -> disease names
    app/models/feature_columns.json  - exact ordered list of symptom columns
    app/models/metadata.json         - performance + class info

This mirrors the exploration/ensemble approach from the standalone EDA
notebook, trimmed to the essentials needed to ship a reliable model file.
"""

import os
import json
import warnings

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.naive_bayes import BernoulliNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.svm import SVC

warnings.filterwarnings("ignore")

RANDOM_STATE = 42
DATA_DIR = os.path.join(os.path.dirname(__file__), "app", "data")
MODELS_DIR = os.path.join(os.path.dirname(__file__), "app", "models")


def load_and_clean_training_data():
    df = pd.read_csv(os.path.join(DATA_DIR, "Training.csv"))

    # Fix duplicated `fluid_overload` column (second copy carries real signal).
    fluid_cols = [c for c in df.columns if c.startswith("fluid_overload")]
    if len(fluid_cols) > 1:
        merged = df[fluid_cols].sum(axis=1).clip(upper=1)
        df = df.drop(columns=fluid_cols)
        df["fluid_overload"] = merged

    # Drop exact duplicate rows BEFORE splitting (dataset has ~94% duplication).
    df = df.drop_duplicates().reset_index(drop=True)
    return df


def main():
    os.makedirs(MODELS_DIR, exist_ok=True)

    df = load_and_clean_training_data()
    feature_cols = [c for c in df.columns if c != "prognosis"]

    # Lightweight derived feature, same as the EDA notebook.
    df["symptom_count"] = df[feature_cols].sum(axis=1)
    feature_columns = feature_cols + ["symptom_count"]

    X = df[feature_columns].copy()
    label_encoder = LabelEncoder()
    y = label_encoder.fit_transform(df["prognosis"])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    rf = RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE)
    svc = SVC(probability=True, C=1, kernel="linear", random_state=RANDOM_STATE)
    knn = KNeighborsClassifier(n_neighbors=3)
    logreg = LogisticRegression(max_iter=2000, C=1, random_state=RANDOM_STATE)
    nb = BernoulliNB()

    voting_clf = VotingClassifier(
        estimators=[("rf", rf), ("svc", svc), ("knn", knn), ("logreg", logreg), ("nb", nb)],
        voting="soft",
        n_jobs=-1,
    )
    voting_clf.fit(X_train, y_train)

    y_pred = voting_clf.predict(X_test)
    test_acc = accuracy_score(y_test, y_pred)
    test_f1 = f1_score(y_test, y_pred, average="macro")

    print(f"Voting ensemble — test accuracy: {test_acc:.4f}, macro F1: {test_f1:.4f}")

    # Refit on the FULL cleaned dataset for the shipped model (maximizes
    # coverage of the known disease/symptom fingerprints at inference time).
    voting_clf.fit(X, y)

    joblib.dump(voting_clf, os.path.join(MODELS_DIR, "best_model.pkl"))
    joblib.dump(label_encoder, os.path.join(MODELS_DIR, "label_encoder.pkl"))

    with open(os.path.join(MODELS_DIR, "feature_columns.json"), "w") as f:
        json.dump(feature_columns, f, indent=2)

    metadata = {
        "model_type": "VotingClassifier (RF + SVC + KNN + LogReg + NaiveBayes)",
        "test_accuracy": float(test_acc),
        "test_f1_macro": float(test_f1),
        "n_classes": int(len(label_encoder.classes_)),
        "n_features": int(len(feature_columns)),
        "classes": label_encoder.classes_.tolist(),
    }
    with open(os.path.join(MODELS_DIR, "metadata.json"), "w") as f:
        json.dump(metadata, f, indent=2)

    print("Saved model artifacts to", MODELS_DIR)


if __name__ == "__main__":
    main()

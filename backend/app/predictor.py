"""
predictor.py — loads the trained model + artifacts once at startup and
exposes a single predict() entry point used by the API routes.
"""

import json
import os

import joblib
import numpy as np
import pandas as pd

from app.data_loader import MedicalKnowledgeBase, normalize_disease, normalize_symptom

MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")

# Risk-level thresholds based on the cumulative severity weight of reported
# symptoms (weights come from Symptom-severity.csv, roughly 1-7 per symptom).
RISK_THRESHOLDS = [
    (13, "High"),
    (7, "Moderate"),
]


def _risk_level(total_score: int) -> str:
    for threshold, label in RISK_THRESHOLDS:
        if total_score >= threshold:
            return label
    return "Low"


class DiseasePredictor:
    def __init__(self):
        self.model = joblib.load(os.path.join(MODELS_DIR, "best_model.pkl"))
        self.label_encoder = joblib.load(os.path.join(MODELS_DIR, "label_encoder.pkl"))

        with open(os.path.join(MODELS_DIR, "feature_columns.json")) as f:
            self.feature_columns = json.load(f)

        with open(os.path.join(MODELS_DIR, "metadata.json")) as f:
            self.metadata = json.load(f)

        self.kb = MedicalKnowledgeBase()

        # Map normalized symptom name -> actual training column name, so user
        # input (which may have different spacing) still resolves correctly.
        self._symptom_lookup = {
            normalize_symptom(col): col
            for col in self.feature_columns
            if col != "symptom_count"
        }

    @property
    def all_symptoms(self) -> list[str]:
        return [c for c in self.feature_columns if c != "symptom_count"]

    @property
    def all_diseases(self) -> list[str]:
        return list(self.label_encoder.classes_)

    def predict(self, symptoms: list[str], top_k: int = 3) -> dict:
        matched_columns: list[str] = []
        matched_input: list[str] = []
        unmatched: list[str] = []

        for raw_symptom in symptoms:
            key = normalize_symptom(raw_symptom)
            col = self._symptom_lookup.get(key)
            if col:
                matched_columns.append(col)
                matched_input.append(raw_symptom.strip())
            else:
                unmatched.append(raw_symptom.strip())

        input_vec = pd.Series(0, index=self.feature_columns)
        input_vec[matched_columns] = 1
        if "symptom_count" in input_vec.index:
            input_vec["symptom_count"] = len(matched_columns)

        X_input = input_vec.values.reshape(1, -1)
        probs = self.model.predict_proba(X_input)[0]

        top_idx = np.argsort(probs)[::-1][:top_k]
        ranked = [
            (self.kb.get_display_name(self.label_encoder.inverse_transform([i])[0]), float(probs[i]))
            for i in top_idx
        ]
        predicted_disease, confidence = ranked[0]
        alternates = [
            {"disease": name, "probability": prob} for name, prob in ranked[1:]
        ]

        severity_items = [
            {"symptom": s, "severity": self.kb.get_symptom_severity(s)}
            for s in matched_columns
        ]
        total_severity = sum(item["severity"] for item in severity_items)

        info = self.kb.get_disease_info(predicted_disease)

        return {
            "predicted_disease": info["disease"],
            "confidence": confidence,
            "alternates": alternates,
            "description": info["description"],
            "medications": info["medications"],
            "diet": info["diet"],
            "precautions": info["precautions"],
            "workout": info["workout"],
            "matched_symptoms": matched_input,
            "unmatched_symptoms": unmatched,
            "symptom_severity": severity_items,
            "total_severity_score": int(total_severity),
            "risk_level": _risk_level(total_severity),
        }

    def symptom_catalog(self) -> list[dict]:
        catalog = [
            {
                "id": s,
                "label": s.replace("_", " ").strip().title(),
                "severity": self.kb.get_symptom_severity(s),
            }
            for s in self.all_symptoms
        ]
        return sorted(catalog, key=lambda x: x["label"])

    def disease_catalog(self) -> list[str]:
        return sorted(
            self.kb.display_names.get(normalize_disease(d), d)
            for d in self.all_diseases
        )


# Singleton instance, loaded once when the FastAPI app starts.
predictor = DiseasePredictor()

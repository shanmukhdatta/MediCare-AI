"""
data_loader.py

Loads and normalizes all supplementary datasets (description, diets,
medications, precautions, workout, symptom severity) and builds clean,
disease-name-keyed lookup dictionaries for the API to serve.

The raw CSVs do not agree on naming:
  - Training.csv has trailing/double spaces and one outright typo
    ("Peptic ulcer diseae") that the supplementary files spell correctly.
  - Symptom-severity.csv uses different internal spacing for a few
    symptom names than Training.csv's column headers
    (e.g. "spotting_ urination" vs "spotting_urination").

Every lookup here is keyed by a normalized disease/symptom name so all
files agree regardless of their original spelling/spacing.
"""

import ast
import os
import re

import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

# Manual fix for the one genuine typo that whitespace-normalization can't catch.
_DISEASE_TYPO_FIXES = {
    "peptic ulcer diseae": "peptic ulcer disease",
}


def normalize_disease(name: str) -> str:
    """Lowercase, collapse internal whitespace, strip, and fix known typos."""
    cleaned = re.sub(r"\s+", " ", str(name).strip()).lower()
    return _DISEASE_TYPO_FIXES.get(cleaned, cleaned)


def normalize_symptom(name: str) -> str:
    """Lowercase and remove ALL whitespace so spacing variants line up."""
    cleaned = re.sub(r"\s+", "", str(name).strip()).lower()
    cleaned = re.sub(r"_+", "_", cleaned)
    return cleaned


def _parse_list_string(value) -> list:
    """diets.csv / medications.csv store values like "['A', 'B', 'C']" as text."""
    if pd.isna(value):
        return []
    try:
        parsed = ast.literal_eval(value)
        if isinstance(parsed, list):
            return [str(item).strip() for item in parsed if str(item).strip()]
    except (ValueError, SyntaxError):
        pass
    return [str(value).strip()]


class MedicalKnowledgeBase:
    """Loads every supplementary CSV once and exposes normalized lookups."""

    def __init__(self, data_dir: str = DATA_DIR):
        self.data_dir = data_dir

        self.descriptions: dict[str, str] = {}
        self.medications: dict[str, list[str]] = {}
        self.diets: dict[str, list[str]] = {}
        self.precautions: dict[str, list[str]] = {}
        self.workouts: dict[str, list[str]] = {}
        self.severity: dict[str, int] = {}
        self.display_names: dict[str, str] = {}

        self._load_descriptions()
        self._load_medications()
        self._load_diets()
        self._load_precautions()
        self._load_workouts()
        self._load_severity()

    def _register_display_name(self, normalized: str, original: str):
        # Keep the cleanest-looking original spelling we've seen for display.
        if normalized not in self.display_names:
            self.display_names[normalized] = original.strip()

    def _load_descriptions(self):
        df = pd.read_csv(os.path.join(self.data_dir, "description.csv"))
        for _, row in df.iterrows():
            key = normalize_disease(row["Disease"])
            self.descriptions[key] = str(row["Description"]).strip()
            self._register_display_name(key, row["Disease"])

    def _load_medications(self):
        df = pd.read_csv(os.path.join(self.data_dir, "medications.csv"))
        for _, row in df.iterrows():
            key = normalize_disease(row["Disease"])
            self.medications[key] = _parse_list_string(row["Medication"])

    def _load_diets(self):
        df = pd.read_csv(os.path.join(self.data_dir, "diets.csv"))
        for _, row in df.iterrows():
            key = normalize_disease(row["Disease"])
            self.diets[key] = _parse_list_string(row["Diet"])

    def _load_precautions(self):
        df = pd.read_csv(os.path.join(self.data_dir, "precautions_df.csv"))
        precaution_cols = [c for c in df.columns if c.lower().startswith("precaution")]
        for _, row in df.iterrows():
            key = normalize_disease(row["Disease"])
            values = [
                str(row[c]).strip()
                for c in precaution_cols
                if pd.notna(row[c]) and str(row[c]).strip()
            ]
            self.precautions[key] = values

    def _load_workouts(self):
        df = pd.read_csv(os.path.join(self.data_dir, "workout_df.csv"))
        for disease, group in df.groupby("disease"):
            key = normalize_disease(disease)
            items = [str(w).strip() for w in group["workout"] if pd.notna(w)]
            # de-duplicate while preserving order
            seen = set()
            deduped = []
            for item in items:
                if item not in seen:
                    seen.add(item)
                    deduped.append(item)
            self.workouts[key] = deduped

    def _load_severity(self):
        df = pd.read_csv(os.path.join(self.data_dir, "Symptom-severity.csv"))
        for _, row in df.iterrows():
            symptom = normalize_symptom(row["Symptom"])
            if symptom == "prognosis":
                continue  # stray row present in the raw file
            try:
                self.severity[symptom] = int(row["weight"])
            except (ValueError, TypeError):
                continue

    def get_disease_info(self, disease_name: str) -> dict:
        key = normalize_disease(disease_name)
        return {
            "disease": self.display_names.get(key, disease_name.strip()),
            "description": self.descriptions.get(key, "No description available for this condition yet."),
            "medications": self.medications.get(key, []),
            "diet": self.diets.get(key, []),
            "precautions": self.precautions.get(key, []),
            "workout": self.workouts.get(key, []),
        }

    def get_display_name(self, disease_name: str) -> str:
        """Resolve any raw label (including known typos/whitespace variants)
        to the clean, correctly-spelled display name used across the app."""
        key = normalize_disease(disease_name)
        return self.display_names.get(key, disease_name.strip())

    def get_symptom_severity(self, symptom_name: str) -> int:
        return self.severity.get(normalize_symptom(symptom_name), 0)

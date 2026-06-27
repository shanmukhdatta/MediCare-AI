"""
schemas.py — Pydantic request/response models for the API.
"""

from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    symptoms: list[str] = Field(
        ...,
        min_length=1,
        description="List of symptom identifiers reported by the patient.",
        examples=[["itching", "skin_rash", "nodal_skin_eruptions"]],
    )


class AlternateDisease(BaseModel):
    disease: str
    probability: float


class SymptomSeverityItem(BaseModel):
    symptom: str
    severity: int


class PredictResponse(BaseModel):
    predicted_disease: str
    confidence: float
    alternates: list[AlternateDisease]
    description: str
    medications: list[str]
    diet: list[str]
    precautions: list[str]
    workout: list[str]
    matched_symptoms: list[str]
    unmatched_symptoms: list[str]
    symptom_severity: list[SymptomSeverityItem]
    total_severity_score: int
    risk_level: str


class SymptomInfo(BaseModel):
    id: str
    label: str
    severity: int


class SymptomListResponse(BaseModel):
    symptoms: list[SymptomInfo]
    count: int


class DiseaseInfoResponse(BaseModel):
    disease: str
    description: str
    medications: list[str]
    diet: list[str]
    precautions: list[str]
    workout: list[str]


class DiseaseListResponse(BaseModel):
    diseases: list[str]
    count: int


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    n_classes: int
    n_features: int

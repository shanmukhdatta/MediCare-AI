"""
main.py — FastAPI backend for the Medicine Recommendation System.

Routes:
    GET  /api/health            - service + model health check
    GET  /api/symptoms          - full symptom catalog (id, label, severity)
    GET  /api/diseases          - full list of supported diseases
    GET  /api/disease/{name}    - description/medication/diet/precaution/workout for one disease
    POST /api/predict           - predict disease from a list of symptoms
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.predictor import predictor
from app.schemas import (
    DiseaseInfoResponse,
    DiseaseListResponse,
    HealthResponse,
    PredictRequest,
    PredictResponse,
    SymptomListResponse,
)
from app.data_loader import normalize_disease

app = FastAPI(
    title="MediCare AI — Medicine Recommendation System API",
    description="Predicts likely conditions from reported symptoms and returns "
                "medications, diet, precautions, and workout recommendations.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse, tags=["System"])
def health():
    return HealthResponse(
        status="ok",
        model_loaded=predictor.model is not None,
        n_classes=len(predictor.all_diseases),
        n_features=len(predictor.all_symptoms),
    )


@app.get("/api/symptoms", response_model=SymptomListResponse, tags=["Reference"])
def get_symptoms():
    catalog = predictor.symptom_catalog()
    return SymptomListResponse(symptoms=catalog, count=len(catalog))


@app.get("/api/diseases", response_model=DiseaseListResponse, tags=["Reference"])
def get_diseases():
    diseases = predictor.disease_catalog()
    return DiseaseListResponse(diseases=diseases, count=len(diseases))


@app.get("/api/disease/{disease_name}", response_model=DiseaseInfoResponse, tags=["Reference"])
def get_disease_info(disease_name: str):
    key = normalize_disease(disease_name)
    if key not in {normalize_disease(d) for d in predictor.all_diseases}:
        raise HTTPException(status_code=404, detail=f"Unknown disease: '{disease_name}'")
    info = predictor.kb.get_disease_info(disease_name)
    return DiseaseInfoResponse(**info)


@app.post("/api/predict", response_model=PredictResponse, tags=["Prediction"])
def predict(payload: PredictRequest):
    if not payload.symptoms:
        raise HTTPException(status_code=400, detail="At least one symptom is required.")

    result = predictor.predict(payload.symptoms)

    if not result["matched_symptoms"]:
        raise HTTPException(
            status_code=400,
            detail=(
                "None of the provided symptoms were recognized. "
                "Check GET /api/symptoms for valid symptom identifiers."
            ),
        )

    return PredictResponse(**result)

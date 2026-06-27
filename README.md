# MediCare AI — Medicine Recommendation System

An AI-assisted symptom checker built as a college minor project. A FastAPI
backend serves predictions from an ensemble machine learning model trained
on a symptom–disease dataset; a static HTML/CSS/JS frontend provides a
clinic-styled interface for entering symptoms and viewing a full care report
(predicted condition, confidence, medications, diet, precautions, and a
recovery routine).

## Project structure

```
medicine-recommendation-system/
├── backend/
│   ├── app/
│   │   ├── data/              7 supplementary CSVs + Training.csv
│   │   ├── models/            trained model + label encoder + metadata (pre-built)
│   │   ├── data_loader.py     loads & normalizes all reference datasets
│   │   ├── predictor.py       loads the model, runs inference
│   │   ├── schemas.py         Pydantic request/response models
│   │   └── main.py            FastAPI app + routes
│   ├── train_model.py         standalone script to retrain the model
│   └── requirements.txt
├── frontend/
│   ├── index.html             landing / intro page
│   ├── checker.html           symptom selection page
│   ├── results.html           prediction report page
│   └── assets/
│       ├── css/                base design system + per-page styles
│       └── js/                 symptom catalog, config, page logic
├── .firebaserc                Firebase project configuration
├── firebase.json              Firebase Hosting configuration
└── render.yaml                Render blueprint for backend deployment
```

## Running it

### 1. Backend (FastAPI)

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 -m uvicorn app.main:app --reload --port 8000
```

The API will be live at `http://localhost:8000`. Interactive docs are at
`http://localhost:8000/docs`.

The model is already trained and saved under `app/models/`. You only need to
run `train_model.py` again if you change `Training.csv` or want to retrain:

```bash
python3 train_model.py
```

### 2. Frontend (static site)

The frontend is plain HTML/CSS/JS — no build step. Serve it with any static
file server, for example:

```bash
cd frontend
python3 -m http.server 5500
```

Then open `http://localhost:5500/index.html` in your browser.

> The frontend calls the backend at `http://localhost:8000` by default. If
> you run the backend on a different host/port, update `API_BASE_URL` in
> `frontend/assets/js/config.js`.

## Online Deployment

The application is deployed live and publicly accessible:

*   **Live Web Application (Firebase Hosting)**: [https://medicare-ai-7cc60.web.app](https://medicare-ai-7cc60.web.app)
*   **Live Backend API Server (Render)**: [https://medicare-ai-backend-blj4.onrender.com](https://medicare-ai-backend-blj4.onrender.com)

### Deployment Architecture & Configuration:

1.  **Frontend (Firebase Hosting)**:
    *   Hosted on Google Firebase Hosting.
    *   Configured via [firebase.json](firebase.json) and [.firebaserc](.firebaserc).
    *   To deploy changes to the live site, run:
        ```bash
        firebase deploy --only hosting
        ```

2.  **Backend (Render Web Service)**:
    *   Hosted on Render's Python environment.
    *   Configured via the [render.yaml](render.yaml) blueprint at the repository root.
    *   Whenever new changes are pushed to the `main` branch of the GitHub repository `https://github.com/shanmukhdatta/MediCare-AI`, Render automatically builds and deploys the backend server.

## How it works

1. **Data cleaning** — `Training.csv` ships with a duplicated `fluid_overload`
   column and ~94% duplicate rows; both are cleaned before training.
   Disease/symptom names also differ slightly in spelling and spacing across
   the supplementary CSVs (e.g. `"Peptic ulcer diseae"` vs `"Peptic ulcer
   disease"`, `"Hypertension "` with a trailing space) — `data_loader.py`
   normalizes all of these so every lookup resolves correctly regardless of
   which file it came from.
2. **Model** — a soft-voting ensemble (Random Forest, SVM, KNN, Logistic
   Regression, Naive Bayes) trained on the cleaned symptom data.
3. **Prediction** — `POST /api/predict` takes a list of symptom names, returns
   the most likely condition with a confidence score, the next two
   alternatives, a severity-weighted risk level, and the full recommendation
   set (medications, diet, precautions, recovery routine) pulled from the
   supplementary reference data.

## API reference

| Method | Endpoint              | Description                                  |
|--------|------------------------|-----------------------------------------------|
| GET    | `/api/health`          | Service + model health check                  |
| GET    | `/api/symptoms`        | Full list of recognized symptoms with severity |
| GET    | `/api/diseases`        | Full list of supported conditions              |
| GET    | `/api/disease/{name}`  | Description, medication, diet, etc. for one disease |
| POST   | `/api/predict`         | `{"symptoms": [...]}` → full prediction report |

## Disclaimer

This is an educational project demonstrating applied machine learning. It is
**not a medical device** and must not be used as a substitute for
professional medical advice or diagnosis.

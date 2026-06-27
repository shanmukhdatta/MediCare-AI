# Dataset Preview & Integration Report

We have verified and previewed the datasets in the Medicine Recommendation System: `Training.csv` and `description.csv`.

## Verification Status

Both files load and process successfully without any errors or bugs. We ran integration tests on the Python data loader, model training pipelines, backend FastAPI server, and HTML5/JS frontend to confirm full system functionality.

> [!NOTE]
> There are minor discrepancies in the raw dataset labels (e.g. spelling typos like `"Peptic ulcer diseae"` and trailing spaces in `"Diabetes "` or `"Hypertension "`), but the backend's data loader has built-in normalization rules (`normalize_disease` and `normalize_symptom`) that successfully resolve and match these discrepancies automatically at runtime.

---

## 1. `Training.csv` Preview

* **File Location**: [Training.csv](file:///c:/AI/Medicine%20recommendation%20system/backend/app/data/Training.csv) (also copied in [Training/Training.csv](file:///c:/AI/Medicine%20recommendation%20system/Training/Training.csv))
* **Dimensions**: 4,920 rows × 133 columns (132 symptom features + 1 target classification column `prognosis`)

### Sample Columns & Rows
Here is a subset of the first 5 symptom features and the target `prognosis`:

| itching | skin_rash | nodal_skin_eruptions | continuous_sneezing | shivering | prognosis |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 1 | 1 | 0 | 0 | Fungal infection |
| 0 | 1 | 1 | 0 | 0 | Fungal infection |
| 1 | 0 | 1 | 0 | 0 | Fungal infection |
| 1 | 1 | 0 | 0 | 0 | Fungal infection |
| 1 | 1 | 1 | 0 | 0 | Fungal infection |

### Target Disease Class Distribution (Top 10)
Each of the 41 supported conditions is represented by exactly 120 samples in the dataset, ensuring a balanced training dataset.

| Disease Class | Sample Count |
| :--- | :--- |
| Fungal infection | 120 |
| Allergy | 120 |
| GERD | 120 |
| Chronic cholestasis | 120 |
| Drug Reaction | 120 |
| Peptic ulcer disease (diseae) | 120 |
| AIDS | 120 |
| Diabetes | 120 |
| Gastroenteritis | 120 |
| Bronchial Asthma | 120 |

---

## 2. `description.csv` Preview

* **File Location**: [description.csv](file:///c:/AI/Medicine%20recommendation%20system/backend/app/data/description.csv)
* **Dimensions**: 41 rows × 2 columns (`Disease`, `Description`)

### Sample Data Rows

| Disease | Description |
| :--- | :--- |
| **Fungal infection** | Fungal infection is a common skin condition caused by fungi. |
| **Allergy** | Allergy is an immune system reaction to a substance in the environment. |
| **GERD** | GERD (Gastroesophageal Reflux Disease) is a digestive disorder that affects the lower esophageal sphincter. |
| **Chronic cholestasis** | Chronic cholestasis is a condition where bile flow from the liver is reduced for a prolonged period. |
| **Drug Reaction** | Drug Reaction occurs when the body reacts adversely to a medication. |
| **Peptic ulcer disease** | Peptic ulcer disease involves sores that develop on the inner lining of the stomach and small intestine. |
| **AIDS** | AIDS (Acquired Immunodeficiency Syndrome) is a disease caused by HIV that weakens the immune system. |
| **Diabetes** | Diabetes is a chronic condition that affects how the body processes blood sugar. |
| **Gastroenteritis** | Gastroenteritis is an inflammation of the stomach and intestines, typically caused by a virus or bacteria. |
| **Bronchial Asthma** | Bronchial Asthma is a respiratory condition characterized by inflammation of the airways. |

---

## 3. End-to-End System Preview

We started the local Python backend server (`port 8000`) and the HTTP frontend server (`port 8080`) and verified the entire user prediction workflow inside a live browser session.

### Home Page Layout
![MediCare AI Home Page](C:/Users/shanm/.gemini/antigravity-ide/brain/7c4ba3f6-f03e-490d-a64a-c12a9593d567/home_page_1782541599509.png)

### Recommendation Results Layout
Here is the prediction report generated when the user selects `"itching"` and `"skin rash"` as symptoms, successfully showing **Fungal infection** as predicted from the loaded `Training.csv` and described from `description.csv`:
![MediCare AI Prediction Results](C:/Users/shanm/.gemini/antigravity-ide/brain/7c4ba3f6-f03e-490d-a64a-c12a9593d567/results_page_1782541711624.png)

### Interactive flow walkthrough
You can watch the full prediction workflow in action below:
![Interactive Prediction Flow](C:/Users/shanm/.gemini/antigravity-ide/brain/7c4ba3f6-f03e-490d-a64a-c12a9593d567/med_app_interactive_1782541579997.webp)

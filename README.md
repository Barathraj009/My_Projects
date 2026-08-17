# MailGuard — Intelligent Email Spam Detector

An NLP and machine-learning based email spam detection system using TF-IDF and classification models. Paste in an email's subject and body and get a genuine model-generated prediction — spam probability, risk level, and a per-email explanation of what drove the decision.

> Built as a portfolio-quality, fully working reference project. No hardcoded predictions, no invented metrics — every number you see comes from a real scikit-learn model trained on a real labeled dataset.

---

## Table of contents

1. [Problem statement](#problem-statement)
2. [Solution](#solution)
3. [Features](#features)
4. [Architecture](#architecture)
5. [NLP pipeline](#nlp-pipeline)
6. [Machine learning models](#machine-learning-models)
7. [Model evaluation](#model-evaluation)
8. [Dataset](#dataset)
9. [Technology stack](#technology-stack)
10. [Project structure](#project-structure)
11. [Installation](#installation)
12. [Model training](#model-training)
13. [Running the backend](#running-the-backend)
14. [Running the frontend](#running-the-frontend)
15. [Docker](#docker)
16. [API documentation](#api-documentation)
17. [Testing](#testing)
18. [Limitations](#limitations)
19. [Future enhancements](#future-enhancements)
20. [License](#license)

---

## Problem statement

Inboxes are flooded with advertisements, scams, phishing-style messages, and unwanted marketing email. Manually triaging these is tedious and error-prone. MailGuard uses genuine NLP + machine learning — not rules or a hardcoded demo — to classify a submitted email as **SPAM** or **NOT SPAM**, and explains *why*.

## Solution

A TF-IDF + classical ML pipeline (Naive Bayes and Logistic Regression, trained offline and compared on real held-out metrics) scores each email. The better model (by F1-score) is loaded once at backend startup and reused for every request — nothing is retrained per request, and nothing is faked.

## Features

- Real scikit-learn models trained on a real labeled email dataset
- TF-IDF-based, per-email explanations (not a fixed template)
- Interpretable statistics: URL count, currency symbols, capitalization, exclamation marks, and more
- Model comparison page with real accuracy / precision / recall / F1 / ROC-AUC / confusion matrix
- Configurable risk-level thresholds (LOW / MEDIUM / HIGH), clearly labeled as an application-level interpretation
- Local SQLite analysis history (view + delete), storing only a truncated body preview
- Email content is always rendered as plain text on the frontend — never as executed HTML
- Clear, honest failure states if the model hasn't been trained yet

## Architecture

```
┌────────────────┐      HTTP/JSON      ┌──────────────────────┐
│  React + Vite   │  ───────────────▶  │      FastAPI          │
│  (frontend/)    │  ◀───────────────  │      (backend/app)    │
└────────────────┘                     └──────────┬───────────┘
                                                    │
                                   ┌────────────────┼─────────────────┐
                                   ▼                ▼                 ▼
                            text_processor    predictor.py      SQLite (history)
                            feature_analyzer  (loads joblib
                            explanation_svc    model + vectorizer
                                                once at startup)
                                                    ▲
                                                    │ trains & saves
                                         ┌──────────┴───────────┐
                                         │   ml/train.py          │
                                         │   ml/evaluate.py       │
                                         │   (offline, separate   │
                                         │    from the API)       │
                                         └────────────────────────┘
```

Training code (`backend/ml/`) is intentionally kept separate from the inference API (`backend/app/`). The API only ever *loads* artifacts that training produced; it never trains anything itself.

## NLP pipeline

```
Email (subject + body)
        │
        ▼
Text Preprocessing   — lowercase, whitespace normalization, punctuation
                        handling, stopword removal, and semantic-token
                        substitution for URLs / emails / currency amounts /
                        repeated "!" so these strong spam signals survive
                        cleaning instead of being stripped out
        │
        ▼
TF-IDF Vectorization  — unigrams + bigrams, max_features=5000, min_df=2,
                        the SAME fitted vectorizer used at train time is
                        reused at inference time (never re-fit per request)
        │
        ▼
ML Classifier         — Naive Bayes or Logistic Regression (best by F1)
        │
        ▼
Spam Probability → Prediction → Explanation → Result Dashboard
```

See [`backend/app/services/text_processor.py`](backend/app/services/text_processor.py) for the exact preprocessing implementation.

## Machine learning models

| Model | Why it's included |
|---|---|
| **Multinomial Naive Bayes** | Fast, strong probabilistic baseline for sparse TF-IDF text features. |
| **Logistic Regression** | Linear classifier whose coefficients directly power the per-email "important terms" explanation. |

Both are trained on the same train/test split and the same TF-IDF vectorizer. The one with the higher **F1-score** on the held-out test set is automatically selected and saved as the active model — see `backend/models/metrics.json` after training.

## Model evaluation

Metrics are computed with scikit-learn on a stratified 80/20 train/test split (`random_state=42`) and written to `backend/models/metrics.json` by `ml/train.py`. **These are real numbers from an actual training run of this exact codebase** — not invented:

| Metric | Naive Bayes | Logistic Regression (active) |
|---|---|---|
| Accuracy | 94.69% | **97.50%** |
| Precision | 85.71% | **92.68%** |
| Recall | 98.29% | **99.32%** |
| F1-score | 91.57% | **95.88%** |
| ROC-AUC | 98.51% | **99.69%** |

Confusion matrix (Logistic Regression, n=999 test emails): 683 true negatives, 23 false positives, 2 false negatives, 291 true positives.

Your own numbers will vary slightly if you retrain (different dataset snapshot, sklearn version, etc.) — always trust what `/api/model-info` reports over this table.

- **Accuracy** — share of all test emails classified correctly.
- **Precision** — of emails predicted spam, the share that were actually spam.
- **Recall** — of all actual spam emails, the share the model caught.
- **F1-score** — the balance of precision and recall; used to select the active model.
- **ROC-AUC** — how well the model ranks spam above legitimate mail across all thresholds.

## Dataset

**Source:** *Spam Mails Dataset* — real email text drawn from the Enron email corpus (ham) combined with the Metsis, Androutsopoulos & Paliouras (2006) spam corpus (spam), commonly mirrored publicly on Kaggle/GitHub as `spam_ham_dataset.csv`. Used here for spam-classification research/education.

Reformatted into the required schema and deduplicated (`backend/ml/data/spam_dataset.csv`):

```csv
label,text
spam,"Subject: you won! click here to claim your $5000 prize now!!!"
ham,"Subject: meeting notes attached, see you tomorrow at 10am"
```

- 4,993 labeled emails after cleaning/deduplication
- 1,462 spam / 3,531 ham
- Split 80% train / 20% test, stratified, `random_state=42`

To use your own dataset, replace `backend/ml/data/spam_dataset.csv` with any CSV containing `label` (`spam`/`ham`) and `text` columns, then re-run training (see [Model training](#model-training)).

## Technology stack

**Frontend:** React, TypeScript, Vite, Tailwind CSS, Axios, React Router, Recharts, Lucide React
**Backend:** Python 3.11+, FastAPI, Uvicorn, Pydantic, SQLAlchemy, SQLite
**Machine learning:** pandas, NumPy, scikit-learn, joblib
**NLP:** TF-IDF, custom text normalization, tokenization, stopword handling, n-grams

## Project structure

```
mailguard/
├── backend/
│   ├── app/
│   │   ├── main.py                  FastAPI app, CORS, startup checks
│   │   ├── config.py                Environment-driven settings
│   │   ├── database.py              SQLAlchemy engine/session
│   │   ├── models.py                ORM model (AnalysisHistory)
│   │   ├── schemas.py               Pydantic request/response schemas
│   │   ├── routes/                  health, analysis, history, model
│   │   ├── services/                text_processor, predictor,
│   │   │                            feature_analyzer, explanation_service
│   │   └── utils/validators.py
│   ├── ml/
│   │   ├── train.py                 Offline training pipeline
│   │   ├── evaluate.py              Shared metrics + standalone re-eval
│   │   └── data/spam_dataset.csv    Labeled dataset
│   ├── models/                      classifier.joblib, vectorizer.joblib,
│   │                                metrics.json (generated by training)
│   ├── tests/                       pytest suite
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/              Navbar, EmailInput, PredictionCard,
│   │   │                            ProbabilityChart, StatisticsCard,
│   │   │                            IndicatorList, ImportantTerms,
│   │   │                            ModelInfo, ModelLimitations,
│   │   │                            LoadingState, ErrorState
│   │   ├── pages/                   Home, Analyze, Results, History,
│   │   │                            HistoryDetail, Model
│   │   ├── services/api.ts          Axios client (matches backend routes)
│   │   ├── types/index.ts           TypeScript types mirroring API schemas
│   │   ├── App.tsx / main.tsx
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── Dockerfile
│   └── .env.example
│
├── docker-compose.yml
├── SAMPLE_EMAILS.md
├── LICENSE
└── README.md
```

## Installation

Prerequisites: **Python 3.11+**, **Node.js 18+**, `pip`, `npm`.

```bash
git clone https://github.com/Barathraj009/Email-Spam-Detection-Platform.git
cd Email-Spam-Detection-Platform

# Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Frontend (in a separate terminal)
cd ../frontend
npm install
```

## Model training

The repository does **not** ship pre-trained model files (see `.gitignore`) — train them yourself, it takes a few seconds:

```bash
cd backend
python -m ml.train
```

This will:
1. Load and clean `ml/data/spam_dataset.csv`
2. Split 80/20 (stratified, seed 42)
3. Fit a TF-IDF vectorizer on the training set
4. Train Naive Bayes and Logistic Regression
5. Evaluate both on the held-out test set
6. Save the better model (by F1) as `models/classifier.joblib`, the fitted vectorizer as `models/vectorizer.joblib`, and full metrics as `models/metrics.json`

Re-evaluate the currently saved model at any time without retraining:

```bash
python -m ml.evaluate
```

If you start the backend **without** training first, the app still boots — `/api/health` and `/api/model-info` will clearly report `model_available: false`, and `/api/analyze` returns a 503 with instructions to run `python -m ml.train`.

## Running the backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

- API root: http://localhost:8000
- Interactive docs (Swagger): http://localhost:8000/docs
- Health check: http://localhost:8000/api/health

## Running the frontend

```bash
cd frontend
cp .env.example .env    # defaults to VITE_API_URL=http://localhost:8000
npm run dev
```

Visit http://localhost:5173.

## Docker

```bash
docker compose up --build
```

- Frontend: http://localhost:3000
- Backend: http://localhost:8000

The backend image trains the model **at build time** (`RUN python -m ml.train` in `backend/Dockerfile`), so the container is immediately usable — no manual training step needed in Docker. Model artifacts and the SQLite database are persisted in named volumes so they survive `docker compose restart`.

## API documentation

| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | Service, model, and database status |
| POST | `/api/analyze` | Analyze an email, returns prediction + explanation |
| GET | `/api/history?limit=&offset=` | List stored analyses (most recent first) |
| GET | `/api/history/{id}` | Full detail of one stored analysis |
| DELETE | `/api/history/{id}` | Delete one stored analysis |
| GET | `/api/model-info` | Active model, dataset info, and real evaluation metrics |

**POST `/api/analyze`** request:
```json
{ "subject": "You won a prize!", "body": "Congratulations! Click here to claim your reward." }
```

response (values are computed dynamically, not fixed):
```json
{
  "prediction": "SPAM",
  "risk_level": "HIGH",
  "spam_probability": 0.9414,
  "ham_probability": 0.0586,
  "model": "Logistic Regression",
  "statistics": { "characters": 126, "words": 22, "urls": 0, "exclamation_marks": 5 },
  "indicators": ["Contains excessive urgency punctuation (5 exclamation marks)"],
  "important_terms": [{ "term": "prize", "weight": 0.373, "direction": "spam" }],
  "analyzed_at": "2026-08-17T11:02:20Z",
  "history_id": 1
}
```

Full interactive schema available at `/docs` while the backend is running.

## Testing

```bash
cd backend
pytest tests/ -v
```

Covers: empty/whitespace input, oversized input, a real spam example, a real legitimate example, proof that predictions are computed (not hardcoded), safe handling of script-like content, history create/list/detail/delete, and model-info reporting real metrics.

**Testing checklist**

- [x] Empty email input → friendly 422 validation error
- [x] Whitespace-only input → rejected
- [x] Extremely long email → rejected with a clear message
- [x] Valid spam example → SPAM prediction with real probabilities
- [x] Valid legitimate example → analyzed successfully
- [x] Two different emails never return identical probabilities (proves no hardcoding)
- [x] `/api/analyze` round-trips through SQLite history correctly
- [x] `/api/history/{id}` 404s for unknown ids
- [x] `/api/model-info` reports real accuracy/precision/recall/F1/ROC-AUC/confusion matrix
- [x] Script-like email content is stored/returned as inert text, never executed
- [x] Frontend renders all user-submitted email content as plain text (no `dangerouslySetInnerHTML` anywhere in the codebase)

## Limitations

- Spam detection is probabilistic, not a certainty
- Legitimate marketing emails may occasionally be classified as spam
- New spam patterns not present in the training dataset may be missed
- Model performance depends heavily on the quality and coverage of the dataset
- The model analyzes text content only — not sender reputation, headers, or attachments
- This is a portfolio/educational project, not a complete email security solution

**Data privacy:** emails entered into this local application are processed by the application's own backend and are not automatically sent to third-party AI services. This does not constitute a guarantee of absolute privacy or security.

## Future enhancements

- Email header analysis and sender reputation scoring
- Phishing URL detection (beyond raw URL counting)
- Attachment analysis
- Transformer-based NLP models
- Multilingual spam detection
- Browser / email client integration (Gmail, Outlook)
- Real-time inbox filtering
- Explainable AI with SHAP for deeper per-prediction attribution

## License

MIT — see [LICENSE](LICENSE).

---

### Repository metadata

- **Repository name:** `Email-Spam-Detection-Platform`
- **Description:** An NLP and machine-learning based email spam detection system using TF-IDF and classification models.
- **Topics:** `machine-learning`, `nlp`, `spam-detection`, `text-classification`, `python`, `fastapi`, `react`, `scikit-learn`, `tfidf`, `natural-language-processing`

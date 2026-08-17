# Portfolio & resume copy

## GitHub

- **Repository name:** `mailguard-spam-detector`
- **Description:** An NLP and machine-learning based email spam detection system using TF-IDF and classification models.
- **Topics:** `machine-learning`, `nlp`, `spam-detection`, `text-classification`, `python`, `fastapi`, `react`, `scikit-learn`, `tfidf`, `natural-language-processing`

## LinkedIn

**Project title:** MailGuard — Intelligent Email Spam Detector

**Short description:**
> Built a full-stack email spam detector that combines a TF-IDF + scikit-learn NLP pipeline
> with a FastAPI backend and a React/TypeScript frontend. The system trains and compares
> Naive Bayes and Logistic Regression, automatically selects the stronger model by F1-score,
> and explains each prediction using the model's own learned term weights — no hardcoded
> logic anywhere in the pipeline.

**Technologies:** Python, FastAPI, scikit-learn, pandas, SQLAlchemy, SQLite, React, TypeScript,
Vite, Tailwind CSS, Recharts, Docker

## Resume bullet points (ATS-friendly)

- Built an end-to-end NLP spam-classification pipeline (text preprocessing, TF-IDF
  feature extraction, Naive Bayes and Logistic Regression) in scikit-learn, with automated
  model selection by F1-score on a held-out test set.
- Developed a FastAPI backend serving real-time predictions from a persisted TF-IDF
  vectorizer and classifier, with SQLAlchemy/SQLite-backed analysis history and
  full pytest coverage of validation, prediction, and persistence logic.
- Designed a React + TypeScript frontend with per-email explainability (model-weighted
  term contributions, interpretable text statistics, and Recharts visualizations) to make
  a machine learning model's decisions transparent to end users.

*(Note: exact accuracy/F1/etc. figures are intentionally left out of these bullets since
they will change if you retrain on a different dataset snapshot — pull the current numbers
from your own `models/metrics.json` or the `/model` page before adding them to a resume.)*

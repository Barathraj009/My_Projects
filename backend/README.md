# MailGuard backend

FastAPI + scikit-learn inference API. See the [root README](../README.md) for full
architecture, dataset, and API documentation.

## Quickstart

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m ml.train          # train the model (required once)
uvicorn app.main:app --reload --port 8000
```

Docs: http://localhost:8000/docs · Health: http://localhost:8000/api/health

## Tests

```bash
pytest tests/ -v
```

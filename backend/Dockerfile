FROM python:3.11-slim

WORKDIR /app

# System deps for scikit-learn / numpy wheels
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Train the model at image build time so the container is immediately
# usable. If ml/data/spam_dataset.csv is missing this will fail loudly
# rather than silently shipping a container with no model.
RUN python -m ml.train

# Directory for the SQLite database file (mounted as a volume in
# docker-compose.yml so data survives container restarts).
RUN mkdir -p /app/data

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

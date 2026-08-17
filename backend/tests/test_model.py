def test_model_info_reports_real_metrics(client):
    resp = client.get("/api/model-info")
    assert resp.status_code == 200
    data = resp.json()

    if not data["model_available"]:
        # Acceptable only if the model genuinely has not been trained yet.
        assert "train the model" in data["message"].lower()
        return

    assert data["active_model"] in ("Naive Bayes", "Logistic Regression")
    assert data["dataset_size"] > 0
    assert data["spam_count"] > 0
    assert data["ham_count"] > 0
    assert "naive_bayes" in data["metrics"]
    assert "logistic_regression" in data["metrics"]
    for model_metrics in data["metrics"].values():
        assert 0.0 <= model_metrics["accuracy"] <= 1.0
        assert 0.0 <= model_metrics["f1_score"] <= 1.0
        cm = model_metrics["confusion_matrix"]
        assert cm["true_positive"] >= 0

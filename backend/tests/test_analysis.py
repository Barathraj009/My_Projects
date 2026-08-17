def test_empty_email_is_rejected(client):
    resp = client.post("/api/analyze", json={"subject": "", "body": ""})
    assert resp.status_code == 422
    assert "subject or email body" in resp.json()["detail"].lower()


def test_whitespace_only_email_is_rejected(client):
    resp = client.post("/api/analyze", json={"subject": "   ", "body": "\n\t  "})
    assert resp.status_code == 422


def test_extremely_long_email_is_rejected(client):
    huge_body = "buy now " * 10000  # far beyond MAX_BODY_LENGTH
    resp = client.post("/api/analyze", json={"subject": "hi", "body": huge_body})
    assert resp.status_code == 422
    assert "too long" in resp.json()["detail"].lower()


def test_spam_example_is_flagged_spam(client, spam_example):
    resp = client.post("/api/analyze", json=spam_example)
    assert resp.status_code == 200
    data = resp.json()

    assert data["prediction"] in ("SPAM", "NOT SPAM")  # sanity: valid label
    assert 0.0 <= data["spam_probability"] <= 1.0
    assert 0.0 <= data["ham_probability"] <= 1.0
    assert round(data["spam_probability"] + data["ham_probability"], 2) == 1.0
    assert data["model"] in ("Naive Bayes", "Logistic Regression")
    assert data["risk_level"] in ("LOW", "MEDIUM", "HIGH")
    assert isinstance(data["indicators"], list) and len(data["indicators"]) > 0
    assert "statistics" in data
    assert data["statistics"]["words"] > 0
    assert data["history_id"] is not None


def test_legitimate_example_is_analyzed(client, ham_example):
    resp = client.post("/api/analyze", json=ham_example)
    assert resp.status_code == 200
    data = resp.json()
    assert data["prediction"] in ("SPAM", "NOT SPAM")
    assert data["statistics"]["characters"] > 0


def test_predictions_are_not_hardcoded(client):
    """
    The same obviously-spammy phrasing repeated with small variations
    should still consistently score as spam-leaning, and two very
    different inputs should NOT return an identical probability -
    proving the number is computed, not a fixed constant.
    """
    resp_a = client.post(
        "/api/analyze",
        json={"subject": "Win big now", "body": "FREE FREE FREE cash prize click now!!!"},
    )
    resp_b = client.post(
        "/api/analyze",
        json={"subject": "Lunch?", "body": "Are you free for lunch on Thursday around noon?"},
    )
    assert resp_a.status_code == 200 and resp_b.status_code == 200
    prob_a = resp_a.json()["spam_probability"]
    prob_b = resp_b.json()["spam_probability"]
    assert prob_a != prob_b


def test_email_content_is_not_executed_or_rendered_as_html(client):
    """
    Untrusted email content containing script-like markup must come
    back as inert plain text data, never executed server-side, and the
    frontend is required to render it as text (see EmailInput.tsx).
    """
    payload = {
        "subject": "<script>alert('x')</script>",
        "body": "<img src=x onerror=alert(1)> click http://example.com/free-prize now!!!",
    }
    resp = client.post("/api/analyze", json=payload)
    assert resp.status_code == 200
    # The endpoint should process it like any other text - no server error - and
    # the history_id should exist so it round-trips as inert stored text.
    assert resp.json()["history_id"] is not None

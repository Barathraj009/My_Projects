def test_history_round_trip(client, spam_example):
    analyze_resp = client.post("/api/analyze", json=spam_example)
    history_id = analyze_resp.json()["history_id"]

    list_resp = client.get("/api/history")
    assert list_resp.status_code == 200
    items = list_resp.json()
    assert any(item["id"] == history_id for item in items)

    detail_resp = client.get(f"/api/history/{history_id}")
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert detail["id"] == history_id
    assert detail["subject"] == spam_example["subject"]
    assert "statistics" in detail
    assert "important_terms" in detail

    delete_resp = client.delete(f"/api/history/{history_id}")
    assert delete_resp.status_code == 200
    assert delete_resp.json()["deleted"] is True

    missing_resp = client.get(f"/api/history/{history_id}")
    assert missing_resp.status_code == 404


def test_history_detail_404_for_unknown_id(client):
    resp = client.get("/api/history/999999")
    assert resp.status_code == 404


def test_history_body_is_truncated_not_full_email(client):
    long_body = "This is a normal legitimate message. " * 50
    resp = client.post("/api/analyze", json={"subject": "notes", "body": long_body})
    history_id = resp.json()["history_id"]

    detail = client.get(f"/api/history/{history_id}").json()
    assert len(detail["body_preview"]) < len(long_body)

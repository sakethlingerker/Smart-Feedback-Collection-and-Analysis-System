import pytest

import config
from sentiment_analysis import analyze_sentiment


def _register_user(client, email: str, password: str = "secret123"):
    resp = client.post("/api/auth/register", json={"email": email, "password": password})
    assert resp.status_code == 201
    return resp.get_json()


def test_unauthenticated_protected_endpoints_return_401(client):
    assert client.get("/api/feedback").status_code == 401
    assert client.delete("/api/feedback/1").status_code == 401
    assert client.get("/api/test-email").status_code == 401
    assert client.get("/api/feedback/stats").status_code == 401


def test_non_admin_delete_feedback_returns_403_and_admin_succeeds(client):
    # First registered user is assigned role='admin'
    admin_data = _register_user(client, "first_admin@example.com")
    # Second registered user is assigned role='user'
    user_data = _register_user(client, "regular_user@example.com")
    assert admin_data["user"]["role"] == "admin"
    assert user_data["user"]["role"] == "user"

    # Submit feedback
    fb_resp = client.post(
        "/api/feedback",
        json={"message": "This product works nicely overall!", "rating": 4, "category": "product"},
    )
    assert fb_resp.status_code == 201
    feedback_id = fb_resp.get_json()["id"]

    # Regular user cannot delete feedback
    del_user = client.delete(
        f"/api/feedback/{feedback_id}",
        headers={"Authorization": f"Bearer {user_data['token']}"},
    )
    assert del_user.status_code == 403

    # Regular user cannot access admin feedback list or test-email
    assert (
        client.get(
            "/api/feedback",
            headers={"Authorization": f"Bearer {user_data['token']}"},
        ).status_code
        == 403
    )
    assert (
        client.get(
            "/api/test-email",
            headers={"Authorization": f"Bearer {user_data['token']}"},
        ).status_code
        == 403
    )

    # Admin can delete feedback
    del_admin = client.delete(
        f"/api/feedback/{feedback_id}",
        headers={"Authorization": f"Bearer {admin_data['token']}"},
    )
    assert del_admin.status_code == 200


def test_vader_preserves_raw_punctuation_and_casing():
    plain = analyze_sentiment("Great")
    emphasized = analyze_sentiment("Great!!!")

    assert plain["method"] == "vader"
    assert emphasized["method"] == "vader"
    assert emphasized["polarity"] > plain["polarity"]


def test_resolve_secret_key_fails_loudly_without_dev_mode(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.delenv("FLASK_ENV", raising=False)
    monkeypatch.delenv("DEBUG", raising=False)
    monkeypatch.delenv("TESTING", raising=False)

    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        config._resolve_secret_key()

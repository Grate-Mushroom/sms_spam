import httpx

API_URL = "http://127.0.0.1:8000"


def test_health() -> None:
    response = httpx.get(f"{API_URL}/health", timeout=5.0)

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_model_info() -> None:
    response = httpx.get(f"{API_URL}/model-info", timeout=5.0)

    assert response.status_code == 200
    info = response.json()
    assert info["name"]
    assert info["version"]
    assert info["input"]


def test_predict_returns_label() -> None:
    response = httpx.post(
        f"{API_URL}/predict",
        json={"text": "Are we still meeting at six?"},
        timeout=5.0,
    )

    assert response.status_code == 200
    assert response.json()["label"] in {"ham", "spam"}


def test_predict_rejects_empty_text() -> None:
    response = httpx.post(
        f"{API_URL}/predict",
        json={"text": ""},
        timeout=5.0,
    )

    assert response.status_code == 422

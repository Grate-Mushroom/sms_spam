import httpx


def predict_sms(api_url: str, text: str) -> str:
    # Запрашивает прогноз.
    response = httpx.post(
        f"{api_url}/predict",
        json={"text": text},
        timeout=5.0,
    )
    response.raise_for_status()
    label: str = response.json()["label"]
    return label

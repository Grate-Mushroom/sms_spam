import logging
from pathlib import Path
from typing import Literal, cast

from fastapi import FastAPI
from joblib import load
from pydantic import BaseModel, ConfigDict, Field
from sklearn.pipeline import Pipeline

logger = logging.getLogger("uvicorn.error.sms_api")

model_path = Path(__file__).resolve().parents[1] / "artifacts" / "sms_model.joblib"

try:
    model = cast(Pipeline, load(model_path))
except Exception as error:
    logger.error("Не удалось загрузить модель SMS: %s", type(error).__name__)
    raise

logger.info("Модель классификации SMS загружена")

app = FastAPI(title="Проверка SMS")


class SmsRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    text: str = Field(min_length=1, max_length=1000)


class SmsResult(BaseModel):
    label: Literal["ham", "spam"]


@app.post("/predict")
def predict(message: SmsRequest) -> SmsResult:
    try:
        label = model.predict([message.text])[0]
        result = SmsResult(label=label)
    except Exception as error:
        logger.error("Не удалось выполнить классификацию: %s", type(error).__name__)
        raise

    logger.info("Классификация выполнена")
    return result


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/model-info")
def model_info() -> dict[str, str]:
    return {
        "name": "TF-IDF + Logistic Regression",
        "version": "1.0",
        "input": "text: string",
        "output": "ham | spam",
    }

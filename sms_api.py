from pathlib import Path
from typing import Literal, cast

from fastapi import FastAPI
from joblib import load
from pydantic import BaseModel, ConfigDict, Field
from sklearn.pipeline import Pipeline

model_path = Path(__file__).parent / "artifacts" / "sms_model.joblib"
model = cast(Pipeline, load(model_path))

app = FastAPI(title="Проверка SMS")


class SmsRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    text: str = Field(min_length=1, max_length=1000)


class SmsResult(BaseModel):
    label: Literal["ham", "spam"]


@app.post("/predict")
def predict(message: SmsRequest) -> SmsResult:
    label = model.predict([message.text])[0]
    return SmsResult(label=label)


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

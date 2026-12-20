from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class PredictionRecord:
    id: int
    user_id: int
    input_data: str
    prediction: str
    created_at: datetime

from datetime import UTC, datetime

from web.prediction_domain import PredictionRecord
from web.prediction_service import PredictionService


class MemoryRepository:
    def __init__(self) -> None:
        self.records: list[PredictionRecord] = []

    def add(self, user_id: int, input_data: str, prediction: str) -> None:
        self.records.append(
            PredictionRecord(
                id=len(self.records) + 1,
                user_id=user_id,
                input_data=input_data,
                prediction=prediction,
                created_at=datetime.now(UTC),
            )
        )

    def list_for_user(self, user_id: int) -> list[PredictionRecord]:
        return [record for record in self.records if record.user_id == user_id]


def test_save_and_read_history() -> None:
    service = PredictionService(MemoryRepository())

    service.save(1, "See you at six", "ham")
    service.save(2, "Second user's message", "spam")

    history = service.history(1)

    assert len(history) == 1
    assert history[0].user_id == 1
    assert history[0].input_data == "See you at six"
    assert history[0].prediction == "ham"


def test_empty_history() -> None:
    service = PredictionService(MemoryRepository())

    assert service.history(1) == []

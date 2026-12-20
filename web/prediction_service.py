from typing import Protocol

from web.prediction_domain import PredictionRecord


class PredictionRepository(Protocol):
    def add(
        self,
        user_id: int,
        input_data: str,
        prediction: str,
    ) -> None: ...

    def list_for_user(self, user_id: int) -> list[PredictionRecord]: ...


class PredictionService:
    def __init__(self, repository: PredictionRepository) -> None:
        self.repository = repository

    def save(
        self,
        user_id: int,
        input_data: str,
        prediction: str,
    ) -> None:
        self.repository.add(user_id, input_data, prediction)

    def history(self, user_id: int) -> list[PredictionRecord]:
        return self.repository.list_for_user(user_id)

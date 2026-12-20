from sqlalchemy import select

from web.database import SessionLocal
from web.models import Prediction
from web.prediction_domain import PredictionRecord


class SqlPredictionRepository:
    def add(
        self,
        user_id: int,
        input_data: str,
        prediction: str,
    ) -> None:
        with SessionLocal.begin() as db:
            db.add(
                Prediction(
                    user_id=user_id,
                    input_data=input_data,
                    prediction=prediction,
                )
            )

    def list_for_user(self, user_id: int) -> list[PredictionRecord]:
        statement = (
            select(Prediction)
            .where(Prediction.user_id == user_id)
            .order_by(Prediction.created_at.desc(), Prediction.id.desc())
        )

        with SessionLocal() as db:
            rows = db.scalars(statement).all()
            return [
                PredictionRecord(
                    id=row.id,
                    user_id=row.user_id,
                    input_data=row.input_data,
                    prediction=row.prediction,
                    created_at=row.created_at,
                )
                for row in rows
            ]

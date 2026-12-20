from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from web.auth_domain import Account
from web.database import SessionLocal
from web.models import User


class SqlAccountRepository:
    def add(self, username: str, hashed_password: str) -> bool:
        stmt = (
            insert(User)
            .values(username=username, hashed_password=hashed_password)
            .on_conflict_do_nothing(index_elements=[User.username])
            .returning(User.id)
        )
        with SessionLocal.begin() as db:
            return db.execute(stmt).scalar_one_or_none() is not None

    def find(self, username: str) -> Account | None:
        with SessionLocal() as db:
            user = db.scalars(
                select(User).where(User.username == username)
            ).one_or_none()
            if user is None:
                return None
            return Account(user.id, user.username, user.hashed_password)

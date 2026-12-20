from dataclasses import dataclass


@dataclass(frozen=True)
class Account:
    id: int
    username: str
    hashed_password: str

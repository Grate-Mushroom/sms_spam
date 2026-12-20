from collections.abc import Callable
from typing import Protocol

from web.auth_domain import Account


class AccountRepository(Protocol):
    def add(self, username: str, hashed_password: str) -> bool: ...

    def find(self, username: str) -> Account | None: ...


class AuthService:
    def __init__(
        self,
        accounts: AccountRepository,
        hash_password: Callable[[str], str],
        check_password: Callable[[str, str], bool],
    ) -> None:
        self.accounts = accounts
        self.hash_password = hash_password
        self.check_password = check_password

    def register(self, username: str, password: str) -> str | None:
        if not 3 <= len(username) <= 32 or not username.isalnum():
            return "Логин: от 3 до 32 латинских букв или цифр."
        if not 8 <= len(password) <= 128:
            return "Пароль: от 8 до 128 символов."
        if not self.accounts.add(username, self.hash_password(password)):
            return "Этот логин уже занят."
        return None

    def login(self, username: str, password: str) -> Account | None:
        if not 3 <= len(username) <= 32 or not 8 <= len(password) <= 128:
            return None
        account = self.accounts.find(username)
        if account is None or not self.check_password(
            account.hashed_password, password
        ):
            return None
        return account

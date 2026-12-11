from dataclasses import dataclass


@dataclass(slots=True)
class User:
    id: int | None
    username: str
    password_hash: str

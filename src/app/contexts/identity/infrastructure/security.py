from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.contexts.identity.application.ports import AccessTokens, PasswordHasher
from app.shared.config import Settings


class PwdlibPasswordHasher(PasswordHasher):
    def __init__(self) -> None:
        self._hasher = PasswordHash.recommended()

    def hash(self, password: str) -> str:
        return self._hasher.hash(password)

    def verify(self, password: str, password_hash: str) -> bool:
        return self._hasher.verify(password, password_hash)


class JwtAccessTokens(AccessTokens):
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def issue(self, user_id: int) -> str:
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=self._settings.jwt_expire_minutes)
        return jwt.encode(
            {"sub": str(user_id), "exp": expires_at},
            self._settings.jwt_secret_key,
            algorithm=self._settings.jwt_algorithm,
        )

    def user_id(self, token: str) -> int | None:
        try:
            payload = jwt.decode(
                token,
                self._settings.jwt_secret_key,
                algorithms=[self._settings.jwt_algorithm],
            )
            subject = payload.get("sub")
            if isinstance(subject, str) and subject.isdigit():
                return int(subject)
        except (jwt.InvalidTokenError, ValueError):
            return None
        return None

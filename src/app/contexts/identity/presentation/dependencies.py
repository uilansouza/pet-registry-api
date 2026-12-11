from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.contexts.identity.application.use_cases.auth import AuthUseCases
from app.contexts.identity.domain.entities.user import User
from app.contexts.identity.infrastructure.repositories.user import SqlUserRepository
from app.contexts.identity.infrastructure.security import JwtAccessTokens, PwdlibPasswordHasher
from app.shared.config import Settings, get_settings
from app.shared.database.session import get_session

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
password_hasher = PwdlibPasswordHasher()


def get_auth_use_cases(
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthUseCases:
    return AuthUseCases(SqlUserRepository(session), password_hasher, JwtAccessTokens(settings))


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    use_cases: Annotated[AuthUseCases, Depends(get_auth_use_cases)],
) -> User:
    user = await use_cases.resolve_user(token)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.contexts.identity.application.use_cases.auth import AuthUseCases
from app.contexts.identity.domain.exceptions import UsernameAlreadyRegistered
from app.contexts.identity.presentation.dependencies import get_auth_use_cases
from app.contexts.identity.presentation.schemas.auth import RegisterRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    use_cases: Annotated[AuthUseCases, Depends(get_auth_use_cases)],
):
    try:
        user = await use_cases.register(request.username, request.password)
    except UsernameAlreadyRegistered as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    return {"id": user.id, "username": user.username}


@router.post("/login", response_model=TokenResponse)
async def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    use_cases: Annotated[AuthUseCases, Depends(get_auth_use_cases)],
):
    token = await use_cases.login(form.username, form.password)
    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(access_token=token)

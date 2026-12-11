from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.contexts.identity.presentation.dependencies import get_current_user
from app.contexts.pets_and_owners.application.use_cases.owners import OwnerUseCases
from app.contexts.pets_and_owners.domain.entities.owner import Owner
from app.contexts.pets_and_owners.presentation.dependencies import get_owner_use_cases
from app.contexts.pets_and_owners.presentation.schemas.owners import OwnerCreate, OwnerResponse

router = APIRouter(prefix="/owners", tags=["owners"], dependencies=[Depends(get_current_user)])


@router.post("", response_model=OwnerResponse, status_code=status.HTTP_201_CREATED)
async def create_owner(
    payload: OwnerCreate,
    use_cases: Annotated[OwnerUseCases, Depends(get_owner_use_cases)],
) -> Owner:
    return await use_cases.create(Owner(None, payload.name, payload.address, payload.phone))


@router.get("", response_model=list[OwnerResponse])
async def list_owners(
    use_cases: Annotated[OwnerUseCases, Depends(get_owner_use_cases)],
) -> list[Owner]:
    return await use_cases.list()


@router.get("/{owner_id}", response_model=OwnerResponse)
async def get_owner(
    owner_id: int,
    use_cases: Annotated[OwnerUseCases, Depends(get_owner_use_cases)],
) -> Owner:
    owner = await use_cases.get(owner_id)
    if not owner:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Owner not found")
    return owner


@router.put("/{owner_id}", response_model=OwnerResponse)
async def update_owner(
    owner_id: int,
    payload: OwnerCreate,
    use_cases: Annotated[OwnerUseCases, Depends(get_owner_use_cases)],
) -> Owner:
    owner = await use_cases.update(Owner(owner_id, payload.name, payload.address, payload.phone))
    if not owner:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Owner not found")
    return owner


@router.delete("/{owner_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_owner(
    owner_id: int,
    use_cases: Annotated[OwnerUseCases, Depends(get_owner_use_cases)],
) -> None:
    if not await use_cases.delete(owner_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Owner not found")

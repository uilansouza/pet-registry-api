from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.contexts.identity.presentation.dependencies import get_current_user
from app.contexts.pets_and_owners.application.use_cases.pets import PetUseCases
from app.contexts.pets_and_owners.domain.entities.pet import Pet
from app.contexts.pets_and_owners.domain.exceptions import OwnerNotFound
from app.contexts.pets_and_owners.presentation.dependencies import get_pet_use_cases
from app.contexts.pets_and_owners.presentation.schemas.pets import PetCreate, PetResponse

router = APIRouter(prefix="/pets", tags=["pets"], dependencies=[Depends(get_current_user)])


@router.post("", response_model=PetResponse, status_code=status.HTTP_201_CREATED)
async def create_pet(
    payload: PetCreate,
    use_cases: Annotated[PetUseCases, Depends(get_pet_use_cases)],
) -> Pet:
    try:
        pet = Pet(None, payload.name, payload.age, payload.vaccinated, payload.owner_id)
        return await use_cases.create(pet)
    except OwnerNotFound as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@router.get("", response_model=list[PetResponse])
async def list_pets(use_cases: Annotated[PetUseCases, Depends(get_pet_use_cases)]) -> list[Pet]:
    return await use_cases.list()


@router.get("/{pet_id}", response_model=PetResponse)
async def get_pet(
    pet_id: int,
    use_cases: Annotated[PetUseCases, Depends(get_pet_use_cases)],
) -> Pet:
    pet = await use_cases.get(pet_id)
    if not pet:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pet not found")
    return pet


@router.put("/{pet_id}", response_model=PetResponse)
async def update_pet(
    pet_id: int,
    payload: PetCreate,
    use_cases: Annotated[PetUseCases, Depends(get_pet_use_cases)],
) -> Pet:
    try:
        pet = Pet(pet_id, payload.name, payload.age, payload.vaccinated, payload.owner_id)
        updated_pet = await use_cases.update(pet)
    except OwnerNotFound as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    if not updated_pet:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pet not found")
    return updated_pet


@router.delete("/{pet_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_pet(
    pet_id: int,
    use_cases: Annotated[PetUseCases, Depends(get_pet_use_cases)],
) -> None:
    if not await use_cases.delete(pet_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pet not found")

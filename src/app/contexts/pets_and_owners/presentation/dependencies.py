from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.contexts.pets_and_owners.application.use_cases.owners import OwnerUseCases
from app.contexts.pets_and_owners.application.use_cases.pets import PetUseCases
from app.contexts.pets_and_owners.infrastructure.repositories.owner import SqlOwnerRepository
from app.contexts.pets_and_owners.infrastructure.repositories.pet import SqlPetRepository
from app.shared.database.session import get_session

Session = Annotated[AsyncSession, Depends(get_session)]


def get_owner_use_cases(session: Session) -> OwnerUseCases:
    return OwnerUseCases(SqlOwnerRepository(session))


def get_pet_use_cases(session: Session) -> PetUseCases:
    return PetUseCases(SqlPetRepository(session), SqlOwnerRepository(session))

from app.contexts.pets_and_owners.domain.entities.pet import Pet
from app.contexts.pets_and_owners.domain.exceptions import OwnerNotFound
from app.contexts.pets_and_owners.domain.repositories.owner import OwnerRepository
from app.contexts.pets_and_owners.domain.repositories.pet import PetRepository


class PetUseCases:
    def __init__(self, repository: PetRepository, owner_repository: OwnerRepository) -> None:
        self.repository = repository
        self.owner_repository = owner_repository

    async def create(self, pet: Pet) -> Pet:
        if not await self.owner_repository.get(pet.owner_id):
            raise OwnerNotFound()
        return await self.repository.create(pet)

    async def get(self, pet_id: int) -> Pet | None:
        return await self.repository.get(pet_id)

    async def list(self) -> list[Pet]:
        return await self.repository.list()

    async def update(self, pet: Pet) -> Pet | None:
        if not await self.owner_repository.get(pet.owner_id):
            raise OwnerNotFound()
        return await self.repository.update(pet)

    async def delete(self, pet_id: int) -> bool:
        return await self.repository.delete(pet_id)

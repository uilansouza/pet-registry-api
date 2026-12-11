from app.contexts.pets_and_owners.domain.entities.owner import Owner
from app.contexts.pets_and_owners.domain.repositories.owner import OwnerRepository


class OwnerUseCases:
    def __init__(self, repository: OwnerRepository) -> None:
        self.repository = repository

    async def create(self, owner: Owner) -> Owner:
        return await self.repository.create(owner)

    async def get(self, owner_id: int) -> Owner | None:
        return await self.repository.get(owner_id)

    async def list(self) -> list[Owner]:
        return await self.repository.list()

    async def update(self, owner: Owner) -> Owner | None:
        return await self.repository.update(owner)

    async def delete(self, owner_id: int) -> bool:
        return await self.repository.delete(owner_id)

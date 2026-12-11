from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.contexts.pets_and_owners.domain.entities.pet import Pet
from app.contexts.pets_and_owners.domain.repositories.pet import PetRepository
from app.contexts.pets_and_owners.infrastructure.models import PetModel


def to_pet(model: PetModel) -> Pet:
    return Pet(model.id, model.name, model.age, model.vaccinated, model.owner_id)


class SqlPetRepository(PetRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, pet: Pet) -> Pet:
        model = PetModel(name=pet.name, age=pet.age, vaccinated=pet.vaccinated, owner_id=pet.owner_id)
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return to_pet(model)

    async def get(self, pet_id: int) -> Pet | None:
        model = await self.session.get(PetModel, pet_id)
        return to_pet(model) if model else None

    async def list(self) -> list[Pet]:
        result = await self.session.scalars(select(PetModel).order_by(PetModel.id))
        return [to_pet(model) for model in result]

    async def update(self, pet: Pet) -> Pet | None:
        model = await self.session.get(PetModel, pet.id)
        if not model:
            return None
        model.name, model.age = pet.name, pet.age
        model.vaccinated, model.owner_id = pet.vaccinated, pet.owner_id
        await self.session.commit()
        await self.session.refresh(model)
        return to_pet(model)

    async def delete(self, pet_id: int) -> bool:
        result = await self.session.execute(delete(PetModel).where(PetModel.id == pet_id))
        await self.session.commit()
        return result.rowcount > 0

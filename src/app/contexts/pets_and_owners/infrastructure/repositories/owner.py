from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.contexts.pets_and_owners.domain.entities.owner import Owner
from app.contexts.pets_and_owners.domain.repositories.owner import OwnerRepository
from app.contexts.pets_and_owners.infrastructure.models import OwnerModel


def to_owner(model: OwnerModel) -> Owner:
    return Owner(model.id, model.name, model.address, model.phone)


class SqlOwnerRepository(OwnerRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, owner: Owner) -> Owner:
        model = OwnerModel(name=owner.name, address=owner.address, phone=owner.phone)
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return to_owner(model)

    async def get(self, owner_id: int) -> Owner | None:
        model = await self.session.get(OwnerModel, owner_id)
        return to_owner(model) if model else None

    async def list(self) -> list[Owner]:
        result = await self.session.scalars(select(OwnerModel).order_by(OwnerModel.id))
        return [to_owner(model) for model in result]

    async def update(self, owner: Owner) -> Owner | None:
        model = await self.session.get(OwnerModel, owner.id)
        if not model:
            return None
        model.name, model.address, model.phone = owner.name, owner.address, owner.phone
        await self.session.commit()
        await self.session.refresh(model)
        return to_owner(model)

    async def delete(self, owner_id: int) -> bool:
        result = await self.session.execute(delete(OwnerModel).where(OwnerModel.id == owner_id))
        await self.session.commit()
        return result.rowcount > 0

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.contexts.identity.domain.entities.user import User
from app.contexts.identity.domain.repositories.user import UserRepository
from app.contexts.identity.infrastructure.models import UserModel


def to_user(model: UserModel) -> User:
    return User(model.id, model.username, model.password_hash)


class SqlUserRepository(UserRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, user: User) -> User:
        model = UserModel(username=user.username, password_hash=user.password_hash)
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return to_user(model)

    async def get_by_id(self, user_id: int) -> User | None:
        model = await self.session.get(UserModel, user_id)
        return to_user(model) if model else None

    async def get_by_username(self, username: str) -> User | None:
        model = await self.session.scalar(select(UserModel).where(UserModel.username == username))
        return to_user(model) if model else None

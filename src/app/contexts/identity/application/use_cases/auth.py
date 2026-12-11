from app.contexts.identity.application.ports import AccessTokens, PasswordHasher
from app.contexts.identity.domain.entities.user import User
from app.contexts.identity.domain.exceptions import UsernameAlreadyRegistered
from app.contexts.identity.domain.repositories.user import UserRepository


class AuthUseCases:
    def __init__(
        self,
        repository: UserRepository,
        passwords: PasswordHasher,
        tokens: AccessTokens,
    ) -> None:
        self.repository = repository
        self.passwords = passwords
        self.tokens = tokens

    async def register(self, username: str, password: str) -> User:
        if await self.repository.get_by_username(username):
            raise UsernameAlreadyRegistered()
        return await self.repository.create(User(None, username, self.passwords.hash(password)))

    async def login(self, username: str, password: str) -> str | None:
        user = await self.repository.get_by_username(username)
        if user is None or user.id is None or not self.passwords.verify(password, user.password_hash):
            return None
        return self.tokens.issue(user.id)

    async def resolve_user(self, token: str) -> User | None:
        user_id = self.tokens.user_id(token)
        if user_id is None:
            return None
        return await self.repository.get_by_id(user_id)

from dataclasses import replace
from unittest.mock import create_autospec

import pytest

from app.contexts.identity.application.ports import AccessTokens, PasswordHasher
from app.contexts.identity.application.use_cases.auth import AuthUseCases
from app.contexts.identity.domain.entities.user import User
from app.contexts.identity.domain.exceptions import UsernameAlreadyRegistered
from app.contexts.identity.domain.repositories.user import UserRepository


@pytest.fixture
def repository():
    return create_autospec(UserRepository, instance=True, spec_set=True)


@pytest.fixture
def passwords():
    return create_autospec(PasswordHasher, instance=True, spec_set=True)


@pytest.fixture
def tokens():
    return create_autospec(AccessTokens, instance=True, spec_set=True)


@pytest.fixture
def use_cases(repository, passwords, tokens):
    return AuthUseCases(repository, passwords, tokens)


@pytest.fixture
def user():
    return User(4, "ana", "hash-de-teste")


async def test_register_saves_password_hash(use_cases, repository, passwords, user):
    repository.get_by_username.return_value = None
    repository.create.return_value = user
    passwords.hash.return_value = user.password_hash

    assert await use_cases.register(user.username, "senha-de-teste") == user
    repository.get_by_username.assert_awaited_once_with(user.username)
    passwords.hash.assert_called_once_with("senha-de-teste")
    repository.create.assert_awaited_once_with(replace(user, id=None))


async def test_register_rejects_existing_username(use_cases, repository, passwords, user):
    repository.get_by_username.return_value = user

    with pytest.raises(UsernameAlreadyRegistered):
        await use_cases.register(user.username, "senha-de-teste")

    repository.create.assert_not_called()
    passwords.hash.assert_not_called()


async def test_login_issues_token_for_valid_credentials(
    use_cases, repository, passwords, tokens, user
):
    repository.get_by_username.return_value = user
    passwords.verify.return_value = True
    tokens.issue.return_value = "token-de-teste"

    assert await use_cases.login(user.username, "senha-de-teste") == "token-de-teste"
    repository.get_by_username.assert_awaited_once_with(user.username)
    passwords.verify.assert_called_once_with("senha-de-teste", user.password_hash)
    tokens.issue.assert_called_once_with(user.id)


async def test_login_rejects_wrong_password(use_cases, repository, passwords, tokens, user):
    repository.get_by_username.return_value = user
    passwords.verify.return_value = False

    assert await use_cases.login(user.username, "senha-errada") is None
    passwords.verify.assert_called_once_with("senha-errada", user.password_hash)
    tokens.issue.assert_not_called()


@pytest.mark.parametrize("found_user", [None, User(None, "ana", "hash-de-teste")])
async def test_login_rejects_user_without_persisted_id(
    use_cases, repository, passwords, tokens, found_user
):
    repository.get_by_username.return_value = found_user

    assert await use_cases.login("ana", "senha-de-teste") is None
    passwords.verify.assert_not_called()
    tokens.issue.assert_not_called()


async def test_resolve_user_skips_lookup_for_invalid_token(use_cases, repository, tokens):
    tokens.user_id.return_value = None

    assert await use_cases.resolve_user("token-invalido") is None
    tokens.user_id.assert_called_once_with("token-invalido")
    repository.get_by_id.assert_not_called()


@pytest.mark.parametrize("exists", [True, False])
async def test_resolve_user_looks_up_token_subject(use_cases, repository, tokens, user, exists):
    tokens.user_id.return_value = user.id
    expected = user if exists else None
    repository.get_by_id.return_value = expected

    assert await use_cases.resolve_user("token-de-teste") == expected
    tokens.user_id.assert_called_once_with("token-de-teste")
    repository.get_by_id.assert_awaited_once_with(user.id)

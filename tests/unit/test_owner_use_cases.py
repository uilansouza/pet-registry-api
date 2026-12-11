from dataclasses import replace
from unittest.mock import create_autospec

import pytest

from app.contexts.pets_and_owners.application.use_cases.owners import OwnerUseCases
from app.contexts.pets_and_owners.domain.entities.owner import Owner
from app.contexts.pets_and_owners.domain.repositories.owner import OwnerRepository


@pytest.fixture
def repository():
    return create_autospec(OwnerRepository, instance=True, spec_set=True)


@pytest.fixture
def use_cases(repository):
    return OwnerUseCases(repository)


@pytest.fixture
def owner():
    return Owner(7, "Ana", "Rua A", "12345")


async def test_create_returns_saved_owner(use_cases, repository, owner):
    new_owner = replace(owner, id=None)
    repository.create.return_value = owner

    assert await use_cases.create(new_owner) == owner
    repository.create.assert_awaited_once_with(new_owner)


@pytest.mark.parametrize("exists", [True, False])
async def test_get_returns_owner_or_none(use_cases, repository, owner, exists):
    expected = owner if exists else None
    repository.get.return_value = expected

    assert await use_cases.get(owner.id) == expected
    repository.get.assert_awaited_once_with(owner.id)


async def test_list_returns_owners(use_cases, repository, owner):
    repository.list.return_value = [owner]

    assert await use_cases.list() == [owner]
    repository.list.assert_awaited_once_with()


@pytest.mark.parametrize("exists", [True, False])
async def test_update_returns_updated_owner_or_none(use_cases, repository, owner, exists):
    updated_owner = replace(owner, phone="54321")
    expected = updated_owner if exists else None
    repository.update.return_value = expected

    assert await use_cases.update(updated_owner) == expected
    repository.update.assert_awaited_once_with(updated_owner)


@pytest.mark.parametrize("deleted", [True, False])
async def test_delete_returns_repository_result(use_cases, repository, owner, deleted):
    repository.delete.return_value = deleted

    assert await use_cases.delete(owner.id) is deleted
    repository.delete.assert_awaited_once_with(owner.id)

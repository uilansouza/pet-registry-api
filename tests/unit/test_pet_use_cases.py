from dataclasses import replace
from unittest.mock import create_autospec

import pytest

from app.contexts.pets_and_owners.application.use_cases.pets import PetUseCases
from app.contexts.pets_and_owners.domain.entities.owner import Owner
from app.contexts.pets_and_owners.domain.entities.pet import Pet
from app.contexts.pets_and_owners.domain.exceptions import OwnerNotFound
from app.contexts.pets_and_owners.domain.repositories.owner import OwnerRepository
from app.contexts.pets_and_owners.domain.repositories.pet import PetRepository


@pytest.fixture
def owner_repository():
    repository = create_autospec(OwnerRepository, instance=True, spec_set=True)
    repository.get.return_value = Owner(7, "Ana", "Rua A", "12345")
    return repository


@pytest.fixture
def pet_repository():
    return create_autospec(PetRepository, instance=True, spec_set=True)


@pytest.fixture
def use_cases(pet_repository, owner_repository):
    return PetUseCases(pet_repository, owner_repository)


@pytest.fixture
def pet():
    return Pet(3, "Nina", "2", True, 7)


async def test_create_returns_saved_pet(use_cases, pet_repository, owner_repository, pet):
    new_pet = replace(pet, id=None)
    pet_repository.create.return_value = pet

    assert await use_cases.create(new_pet) == pet
    owner_repository.get.assert_awaited_once_with(pet.owner_id)
    pet_repository.create.assert_awaited_once_with(new_pet)


@pytest.mark.parametrize("operation", ["create", "update"])
async def test_write_rejects_missing_owner(
    operation, use_cases, pet_repository, owner_repository, pet
):
    owner_repository.get.return_value = None
    candidate = replace(pet, id=None) if operation == "create" else pet

    with pytest.raises(OwnerNotFound):
        await getattr(use_cases, operation)(candidate)

    owner_repository.get.assert_awaited_once_with(pet.owner_id)
    pet_repository.create.assert_not_called()
    pet_repository.update.assert_not_called()


@pytest.mark.parametrize("exists", [True, False])
async def test_update_returns_updated_pet_or_none(use_cases, pet_repository, pet, exists):
    updated_pet = replace(pet, vaccinated=False)
    expected = updated_pet if exists else None
    pet_repository.update.return_value = expected

    assert await use_cases.update(updated_pet) == expected
    pet_repository.update.assert_awaited_once_with(updated_pet)


@pytest.mark.parametrize("exists", [True, False])
async def test_get_returns_pet_or_none(use_cases, pet_repository, pet, exists):
    expected = pet if exists else None
    pet_repository.get.return_value = expected

    assert await use_cases.get(pet.id) == expected
    pet_repository.get.assert_awaited_once_with(pet.id)


async def test_list_returns_pets(use_cases, pet_repository, pet):
    pet_repository.list.return_value = [pet]

    assert await use_cases.list() == [pet]
    pet_repository.list.assert_awaited_once_with()


@pytest.mark.parametrize("deleted", [True, False])
async def test_delete_returns_repository_result(use_cases, pet_repository, pet, deleted):
    pet_repository.delete.return_value = deleted

    assert await use_cases.delete(pet.id) is deleted
    pet_repository.delete.assert_awaited_once_with(pet.id)

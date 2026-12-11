from dataclasses import dataclass


@dataclass(slots=True)
class Pet:
    id: int | None
    name: str
    age: str
    vaccinated: bool
    owner_id: int

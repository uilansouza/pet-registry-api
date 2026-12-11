from dataclasses import dataclass


@dataclass(slots=True)
class Owner:
    id: int | None
    name: str
    address: str
    phone: str

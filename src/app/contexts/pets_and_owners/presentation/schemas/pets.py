from pydantic import BaseModel, ConfigDict, Field


class PetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    age: str = Field(min_length=1, max_length=30)
    vaccinated: bool = False
    owner_id: int = Field(gt=0)


class PetResponse(PetCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

from pydantic import BaseModel, ConfigDict, Field


class OwnerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    address: str = Field(min_length=1, max_length=255)
    phone: str = Field(min_length=1, max_length=30)


class OwnerResponse(OwnerCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

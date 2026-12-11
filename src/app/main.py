from fastapi import FastAPI

from app.contexts.identity.presentation.routers import auth
from app.contexts.pets_and_owners.presentation.routers import owners, pets

app = FastAPI(title="Pet API", version="0.1.0", description="CRUD de pets e donos")

app.include_router(auth.router)
app.include_router(owners.router)
app.include_router(pets.router)


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}

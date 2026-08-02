from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.priorities import router as priorities_router
from app.api.todos import router as todos_router
from app.db.crud import seed_priorities
from app.db.models import Base
from app.db.session import engine, async_session


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with async_session() as session:
        await seed_priorities(session)
    yield


app = FastAPI(lifespan=lifespan)

# Allow the deployed todos-ui (Netlify) and local dev servers to call this API
# from the browser. Restrict to these known origins for security.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://deft-capybara-fb31c2.netlify.app",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(todos_router)
app.include_router(priorities_router)

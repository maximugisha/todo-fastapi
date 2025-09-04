from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.database import Base, engine
from modules.auth import models as auth_models  # noqa: F401  ensure model import for metadata
from modules.todos import models as todo_models  # noqa: F401
from modules.auth.router import router as auth_router
from modules.todos.router import router as todos_router
from modules.calendar.router import router as calendar_router

app = FastAPI(title="Modular Todo API")

# CORS (open by default for demo)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create DB tables
Base.metadata.create_all(bind=engine)

# Routers
app.include_router(auth_router)
app.include_router(todos_router)
app.include_router(calendar_router)

@app.get("/")
async def root():
    return {"message": "Todo API running"}

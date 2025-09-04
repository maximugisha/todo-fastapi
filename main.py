from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load variables from a local .env if present (no-op in production if not provided)
load_dotenv()

from core.database import Base, engine
from modules.auth import models as auth_models  # noqa: F401  ensure model import for metadata
from modules.todos import models as todo_models  # noqa: F401
from modules.auth.router import router as auth_router
from modules.todos.router import router as todos_router
from modules.calendar.router import router as calendar_router
from modules.admin.router import router as admin_router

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

# Lightweight migration only for SQLite: ensure users.is_admin exists
try:
    if str(engine.url).startswith("sqlite"):
        from sqlalchemy import text
        with engine.connect() as conn:
            result = conn.execute(text("PRAGMA table_info(users);"))
            cols = [row[1] for row in result]
            if "is_admin" not in cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT 0"))
                conn.commit()
except Exception:
    # best effort; ignore if DB is not SQLite or operation unsupported
    pass

# Routers
app.include_router(auth_router)
app.include_router(todos_router)
app.include_router(calendar_router)
app.include_router(admin_router)

@app.get("/")
async def root():
    return {"message": "Todo API running"}

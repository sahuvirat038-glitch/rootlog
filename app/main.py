from fastapi import FastAPI
from app.routers import auth, user, entries, stats
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine
import app.models

app = FastAPI(title="RootLog API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this before real deployment
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(user.router)
app.include_router(entries.router)
app.include_router(stats.router)
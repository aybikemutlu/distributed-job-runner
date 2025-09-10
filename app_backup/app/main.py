from fastapi import FastAPI
from sqlalchemy import text
from app.db.session import engine
from app.db.base import Base
from app.db import models  # tabloları tanıt
from app.app.api.v1.routes_jobs import router as jobs_router

app = FastAPI(title="Internship Job Runner API", version="0.1.0")

@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

@app.get("/healthz")
def healthz():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ok"}

app.include_router(jobs_router)


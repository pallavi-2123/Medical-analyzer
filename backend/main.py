"""FastAPI application entry point."""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import connect_db, close_db
from routes.auth import router as auth_router
from routes.reports import router as reports_router
from routes.patients import router as patients_router
from config import UPLOAD_DIR


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    yield
    await close_db()


app = FastAPI(
    title="Medical Report Analyzer",
    description="AI-powered medical report analysis with health timeline building",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount uploads
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# Include routers
app.include_router(auth_router)
app.include_router(reports_router)
app.include_router(patients_router)


@app.get("/")
async def root():
    return {"message": "Medical Report Analyzer API", "version": "1.0.0", "status": "running"}


@app.get("/api/health")
async def health():
    return {"status": "healthy"}

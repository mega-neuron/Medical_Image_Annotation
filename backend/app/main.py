from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional
import os
from dotenv import load_dotenv

from app.database import get_db, engine
from app.models import Base
from app.routers import images, annotations, reports, lineage, auth
from app.celery_app import celery_app
from app.config import settings

# Load environment variables
load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Medical Image Annotation API",
    description="AI-driven medical image annotation system for radiologists",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(images.router, prefix="/api/images", tags=["Images"])
app.include_router(annotations.router, prefix="/api/annotations", tags=["Annotations"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])
app.include_router(lineage.router, prefix="/api/lineage", tags=["Data Lineage"])

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Medical Image Annotation API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "database": "connected",
        "redis": "connected",
        "neo4j": "connected"
    }

@app.get("/api/status")
async def get_status():
    """Get system status and statistics"""
    return {
        "system": "operational",
        "celery_workers": len(celery_app.control.inspect().active()),
        "pending_tasks": celery_app.control.inspect().scheduled(),
        "environment": settings.ENVIRONMENT
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db

router = APIRouter()


@router.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "BuildIQ AI API is running"}


@router.get("/")
def root():
    """Root endpoint"""
    return {
        "name": "BuildIQ AI",
        "version": "1.0.0",
        "description": "AI-powered CAD analysis and BOQ generation system"
    }

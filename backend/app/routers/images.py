from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import uuid
from datetime import datetime
from PIL import Image
import json

from app.database import get_db
from app.models import MedicalImage, User
from app.tasks.image_processing import process_medical_image
from app.services.clip_service import CLIPService
from app.config import settings

router = APIRouter()

@router.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    modality: str = Form(...),
    body_part: str = Form(...),
    patient_id: Optional[str] = Form(None),
    study_id: Optional[str] = Form(None),
    series_id: Optional[str] = Form(None),
    instance_id: Optional[str] = Form(None),
    study_date: Optional[datetime] = Form(None),
    db: Session = Depends(get_db)
):
    """Upload a medical image"""
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Generate unique filename
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
        
        # Save file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Get image dimensions
        try:
            with Image.open(file_path) as img:
                width, height = img.size
        except Exception:
            width, height = None, None
        
        # Create database record
        medical_image = MedicalImage(
            filename=unique_filename,
            original_filename=file.filename,
            file_path=file_path,
            file_size=len(content),
            mime_type=file.content_type,
            image_width=width,
            image_height=height,
            modality=modality,
            body_part=body_part,
            patient_id=patient_id,
            study_id=study_id,
            series_id=series_id,
            instance_id=instance_id,
            study_date=study_date,
            uploaded_by_id=1  # Default user, should be from auth
        )
        
        db.add(medical_image)
        db.commit()
        db.refresh(medical_image)
        
        # Start background processing
        task = process_medical_image.delay(medical_image.id)
        
        return {
            "id": medical_image.id,
            "filename": medical_image.filename,
            "status": "uploaded",
            "task_id": task.id,
            "message": "Image uploaded successfully. Processing started."
        }
        
    except Exception as e:
        # Clean up file if database operation fails
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Error uploading image: {str(e)}")

@router.get("/")
async def list_images(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    modality: Optional[str] = Query(None),
    body_part: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """List medical images with optional filtering"""
    query = db.query(MedicalImage)
    
    if modality:
        query = query.filter(MedicalImage.modality == modality)
    if body_part:
        query = query.filter(MedicalImage.body_part == body_part)
    
    images = query.offset(skip).limit(limit).all()
    
    return {
        "images": [
            {
                "id": img.id,
                "filename": img.original_filename,
                "modality": img.modality,
                "body_part": img.body_part,
                "patient_id": img.patient_id,
                "study_id": img.study_id,
                "image_size": f"{img.image_width}x{img.image_height}" if img.image_width else None,
                "created_at": img.created_at,
                "ai_summary": img.ai_summary,
                "ai_confidence": img.ai_confidence
            }
            for img in images
        ],
        "total": query.count(),
        "skip": skip,
        "limit": limit
    }

@router.get("/{image_id}")
async def get_image(image_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a specific image"""
    image = db.query(MedicalImage).filter(MedicalImage.id == image_id).first()
    
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    return {
        "id": image.id,
        "filename": image.original_filename,
        "file_path": image.file_path,
        "modality": image.modality,
        "body_part": image.body_part,
        "patient_id": image.patient_id,
        "study_id": image.study_id,
        "series_id": image.series_id,
        "instance_id": image.instance_id,
        "study_date": image.study_date,
        "image_size": f"{image.image_width}x{image.image_height}" if image.image_width else None,
        "file_size": image.file_size,
        "mime_type": image.mime_type,
        "ai_summary": image.ai_summary,
        "ai_findings": image.ai_findings,
        "ai_confidence": image.ai_confidence,
        "clip_embeddings": image.clip_embeddings,
        "created_at": image.created_at,
        "updated_at": image.updated_at
    }

@router.get("/{image_id}/file")
async def get_image_file(image_id: int, db: Session = Depends(get_db)):
    """Get the actual image file"""
    image = db.query(MedicalImage).filter(MedicalImage.id == image_id).first()
    
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    if not os.path.exists(image.file_path):
        raise HTTPException(status_code=404, detail="Image file not found")
    
    from fastapi.responses import FileResponse
    return FileResponse(
        image.file_path,
        media_type=image.mime_type,
        filename=image.original_filename
    )

@router.post("/{image_id}/similar")
async def find_similar_images(
    image_id: int,
    query_text: str = Form(...),
    top_k: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """Find similar images using CLIP"""
    image = db.query(MedicalImage).filter(MedicalImage.id == image_id).first()
    
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    try:
        clip_service = CLIPService()
        
        # Get all images with embeddings
        images_with_embeddings = db.query(MedicalImage).filter(
            MedicalImage.clip_embeddings.isnot(None)
        ).all()
        
        if not images_with_embeddings:
            raise HTTPException(status_code=400, detail="No images with embeddings found")
        
        # Create embeddings dictionary
        embeddings_dict = {
            img.id: img.clip_embeddings
            for img in images_with_embeddings
        }
        
        # Find similar images
        similar_images = clip_service.find_similar_images(
            query_text, embeddings_dict, top_k
        )
        
        return {
            "query_text": query_text,
            "similar_images": similar_images,
            "total_found": len(similar_images)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error finding similar images: {str(e)}")

@router.delete("/{image_id}")
async def delete_image(image_id: int, db: Session = Depends(get_db)):
    """Delete an image and its file"""
    image = db.query(MedicalImage).filter(MedicalImage.id == image_id).first()
    
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    try:
        # Delete file
        if os.path.exists(image.file_path):
            os.remove(image.file_path)
        
        # Delete database record
        db.delete(image)
        db.commit()
        
        return {"message": "Image deleted successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting image: {str(e)}")

@router.get("/{image_id}/processing-status")
async def get_processing_status(image_id: int, db: Session = Depends(get_db)):
    """Get the processing status of an image"""
    image = db.query(MedicalImage).filter(MedicalImage.id == image_id).first()
    
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    return {
        "image_id": image_id,
        "ai_summary": image.ai_summary,
        "ai_findings": image.ai_findings,
        "ai_confidence": image.ai_confidence,
        "clip_embeddings": bool(image.clip_embeddings),
        "processing_complete": bool(image.ai_summary)
    }

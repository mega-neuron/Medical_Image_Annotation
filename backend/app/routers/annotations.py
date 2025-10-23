from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.database import get_db
from app.models import Annotation, MedicalImage, User
from app.services.lineage_service import LineageService

router = APIRouter()

class AnnotationCreate(BaseModel):
    image_id: int
    annotation_type: str
    coordinates: dict
    label: str
    description: Optional[str] = None
    confidence: Optional[float] = None

class AnnotationUpdate(BaseModel):
    annotation_type: Optional[str] = None
    coordinates: Optional[dict] = None
    label: Optional[str] = None
    description: Optional[str] = None
    confidence: Optional[float] = None
    status: Optional[str] = None

@router.post("/")
async def create_annotation(
    annotation: AnnotationCreate,
    db: Session = Depends(get_db)
):
    """Create a new annotation"""
    try:
        # Verify image exists
        image = db.query(MedicalImage).filter(MedicalImage.id == annotation.image_id).first()
        if not image:
            raise HTTPException(status_code=404, detail="Image not found")
        
        # Create annotation
        db_annotation = Annotation(
            image_id=annotation.image_id,
            created_by_id=1,  # Default user, should be from auth
            annotation_type=annotation.annotation_type,
            coordinates=annotation.coordinates,
            label=annotation.label,
            description=annotation.description,
            confidence=annotation.confidence,
            is_ai_generated=False,
            status="draft"
        )
        
        db.add(db_annotation)
        db.commit()
        db.refresh(db_annotation)
        
        # Track lineage
        lineage_service = LineageService()
        lineage_service.track_annotation_lineage(
            annotation_id=db_annotation.id,
            image_id=annotation.image_id,
            user_id=1,  # Default user
            is_ai_generated=False
        )
        
        return {
            "id": db_annotation.id,
            "image_id": db_annotation.image_id,
            "annotation_type": db_annotation.annotation_type,
            "coordinates": db_annotation.coordinates,
            "label": db_annotation.label,
            "description": db_annotation.description,
            "confidence": db_annotation.confidence,
            "status": db_annotation.status,
            "is_ai_generated": db_annotation.is_ai_generated,
            "created_at": db_annotation.created_at
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating annotation: {str(e)}")

@router.get("/")
async def list_annotations(
    image_id: Optional[int] = Query(None),
    annotation_type: Optional[str] = Query(None),
    label: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    is_ai_generated: Optional[bool] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """List annotations with optional filtering"""
    query = db.query(Annotation)
    
    if image_id:
        query = query.filter(Annotation.image_id == image_id)
    if annotation_type:
        query = query.filter(Annotation.annotation_type == annotation_type)
    if label:
        query = query.filter(Annotation.label.contains(label))
    if status:
        query = query.filter(Annotation.status == status)
    if is_ai_generated is not None:
        query = query.filter(Annotation.is_ai_generated == is_ai_generated)
    
    annotations = query.offset(skip).limit(limit).all()
    
    return {
        "annotations": [
            {
                "id": ann.id,
                "image_id": ann.image_id,
                "annotation_type": ann.annotation_type,
                "coordinates": ann.coordinates,
                "label": ann.label,
                "description": ann.description,
                "confidence": ann.confidence,
                "status": ann.status,
                "is_ai_generated": ann.is_ai_generated,
                "created_at": ann.created_at,
                "updated_at": ann.updated_at
            }
            for ann in annotations
        ],
        "total": query.count(),
        "skip": skip,
        "limit": limit
    }

@router.get("/{annotation_id}")
async def get_annotation(annotation_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a specific annotation"""
    annotation = db.query(Annotation).filter(Annotation.id == annotation_id).first()
    
    if not annotation:
        raise HTTPException(status_code=404, detail="Annotation not found")
    
    return {
        "id": annotation.id,
        "image_id": annotation.image_id,
        "created_by_id": annotation.created_by_id,
        "annotation_type": annotation.annotation_type,
        "coordinates": annotation.coordinates,
        "label": annotation.label,
        "description": annotation.description,
        "confidence": annotation.confidence,
        "status": annotation.status,
        "is_ai_generated": annotation.is_ai_generated,
        "created_at": annotation.created_at,
        "updated_at": annotation.updated_at,
        "reviewed_at": annotation.reviewed_at
    }

@router.put("/{annotation_id}")
async def update_annotation(
    annotation_id: int,
    annotation_update: AnnotationUpdate,
    db: Session = Depends(get_db)
):
    """Update an existing annotation"""
    annotation = db.query(Annotation).filter(Annotation.id == annotation_id).first()
    
    if not annotation:
        raise HTTPException(status_code=404, detail="Annotation not found")
    
    try:
        # Update fields
        update_data = annotation_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(annotation, field, value)
        
        # Update timestamp
        annotation.updated_at = datetime.utcnow()
        
        # If status changed to reviewed, set reviewed_at
        if annotation_update.status == "reviewed" and annotation.status != "reviewed":
            annotation.reviewed_at = datetime.utcnow()
        
        db.commit()
        db.refresh(annotation)
        
        return {
            "id": annotation.id,
            "image_id": annotation.image_id,
            "annotation_type": annotation.annotation_type,
            "coordinates": annotation.coordinates,
            "label": annotation.label,
            "description": annotation.description,
            "confidence": annotation.confidence,
            "status": annotation.status,
            "is_ai_generated": annotation.is_ai_generated,
            "created_at": annotation.created_at,
            "updated_at": annotation.updated_at,
            "reviewed_at": annotation.reviewed_at
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating annotation: {str(e)}")

@router.delete("/{annotation_id}")
async def delete_annotation(annotation_id: int, db: Session = Depends(get_db)):
    """Delete an annotation"""
    annotation = db.query(Annotation).filter(Annotation.id == annotation_id).first()
    
    if not annotation:
        raise HTTPException(status_code=404, detail="Annotation not found")
    
    try:
        db.delete(annotation)
        db.commit()
        
        return {"message": "Annotation deleted successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting annotation: {str(e)}")

@router.get("/{annotation_id}/lineage")
async def get_annotation_lineage(annotation_id: int, db: Session = Depends(get_db)):
    """Get lineage information for an annotation"""
    annotation = db.query(Annotation).filter(Annotation.id == annotation_id).first()
    
    if not annotation:
        raise HTTPException(status_code=404, detail="Annotation not found")
    
    try:
        lineage_service = LineageService()
        lineage_data = lineage_service.trace_data_flow(annotation_id, "Annotation")
        
        return {
            "annotation_id": annotation_id,
            "lineage": lineage_data,
            "image_id": annotation.image_id,
            "created_by_id": annotation.created_by_id,
            "is_ai_generated": annotation.is_ai_generated
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting annotation lineage: {str(e)}")

@router.get("/statistics/summary")
async def get_annotation_statistics(db: Session = Depends(get_db)):
    """Get annotation statistics"""
    try:
        total_annotations = db.query(Annotation).count()
        ai_annotations = db.query(Annotation).filter(Annotation.is_ai_generated == True).count()
        human_annotations = total_annotations - ai_annotations
        
        # Status distribution
        status_counts = db.query(Annotation.status, db.func.count(Annotation.id)).group_by(Annotation.status).all()
        
        # Type distribution
        type_counts = db.query(Annotation.annotation_type, db.func.count(Annotation.id)).group_by(Annotation.annotation_type).all()
        
        # Label distribution
        label_counts = db.query(Annotation.label, db.func.count(Annotation.id)).group_by(Annotation.label).all()
        
        return {
            "total_annotations": total_annotations,
            "ai_annotations": ai_annotations,
            "human_annotations": human_annotations,
            "ai_percentage": (ai_annotations / total_annotations * 100) if total_annotations > 0 else 0,
            "status_distribution": [{"status": status, "count": count} for status, count in status_counts],
            "type_distribution": [{"type": type_name, "count": count} for type_name, count in type_counts],
            "label_distribution": [{"label": label, "count": count} for label, count in label_counts]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting annotation statistics: {str(e)}")

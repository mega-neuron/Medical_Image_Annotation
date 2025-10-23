from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel
from datetime import datetime

from app.database import get_db
from app.models import RadiologyReport, MedicalImage
from app.tasks.image_processing import generate_radiology_report, match_image_with_findings

router = APIRouter()

class ReportCreate(BaseModel):
    image_id: int
    original_text: str

class ReportUpdate(BaseModel):
    original_text: Optional[str] = None
    ai_summary: Optional[str] = None
    ai_findings: Optional[dict] = None
    ai_impression: Optional[str] = None
    ai_recommendations: Optional[str] = None

@router.post("/")
async def create_report(
    report: ReportCreate,
    db: Session = Depends(get_db)
):
    """Create a new radiology report"""
    try:
        # Verify image exists
        image = db.query(MedicalImage).filter(MedicalImage.id == report.image_id).first()
        if not image:
            raise HTTPException(status_code=404, detail="Image not found")
        
        # Check if report already exists
        existing_report = db.query(RadiologyReport).filter(RadiologyReport.image_id == report.image_id).first()
        
        if existing_report:
            # Update existing report
            existing_report.original_text = report.original_text
            existing_report.processing_status = 'pending'
            db.commit()
            db.refresh(existing_report)
            report_id = existing_report.id
        else:
            # Create new report
            db_report = RadiologyReport(
                image_id=report.image_id,
                original_text=report.original_text,
                processing_status='pending'
            )
            db.add(db_report)
            db.commit()
            db.refresh(db_report)
            report_id = db_report.id
        
        # Start background processing
        task = generate_radiology_report.delay(report.image_id, report.original_text)
        
        return {
            "id": report_id,
            "image_id": report.image_id,
            "original_text": report.original_text,
            "processing_status": "pending",
            "task_id": task.id,
            "message": "Report created successfully. AI analysis started."
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating report: {str(e)}")

@router.get("/")
async def list_reports(
    image_id: Optional[int] = None,
    processing_status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List radiology reports with optional filtering"""
    query = db.query(RadiologyReport)
    
    if image_id:
        query = query.filter(RadiologyReport.image_id == image_id)
    if processing_status:
        query = query.filter(RadiologyReport.processing_status == processing_status)
    
    reports = query.all()
    
    return {
        "reports": [
            {
                "id": report.id,
                "image_id": report.image_id,
                "original_text": report.original_text,
                "ai_summary": report.ai_summary,
                "ai_findings": report.ai_findings,
                "ai_impression": report.ai_impression,
                "ai_recommendations": report.ai_recommendations,
                "processing_status": report.processing_status,
                "ai_confidence": report.ai_confidence,
                "processing_time": report.processing_time,
                "created_at": report.created_at,
                "updated_at": report.updated_at
            }
            for report in reports
        ],
        "total": len(reports)
    }

@router.get("/{report_id}")
async def get_report(report_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a specific report"""
    report = db.query(RadiologyReport).filter(RadiologyReport.id == report_id).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    return {
        "id": report.id,
        "image_id": report.image_id,
        "original_text": report.original_text,
        "ai_summary": report.ai_summary,
        "ai_findings": report.ai_findings,
        "ai_impression": report.ai_impression,
        "ai_recommendations": report.ai_recommendations,
        "processing_status": report.processing_status,
        "ai_confidence": report.ai_confidence,
        "processing_time": report.processing_time,
        "created_at": report.created_at,
        "updated_at": report.updated_at
    }

@router.put("/{report_id}")
async def update_report(
    report_id: int,
    report_update: ReportUpdate,
    db: Session = Depends(get_db)
):
    """Update an existing report"""
    report = db.query(RadiologyReport).filter(RadiologyReport.id == report_id).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    try:
        # Update fields
        update_data = report_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(report, field, value)
        
        # Update timestamp
        report.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(report)
        
        return {
            "id": report.id,
            "image_id": report.image_id,
            "original_text": report.original_text,
            "ai_summary": report.ai_summary,
            "ai_findings": report.ai_findings,
            "ai_impression": report.ai_impression,
            "ai_recommendations": report.ai_recommendations,
            "processing_status": report.processing_status,
            "ai_confidence": report.ai_confidence,
            "processing_time": report.processing_time,
            "created_at": report.created_at,
            "updated_at": report.updated_at
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating report: {str(e)}")

@router.post("/summarize")
async def summarize_report(
    image_id: int = Form(...),
    report_text: str = Form(...),
    db: Session = Depends(get_db)
):
    """Generate AI summary for a radiology report"""
    try:
        # Verify image exists
        image = db.query(MedicalImage).filter(MedicalImage.id == image_id).first()
        if not image:
            raise HTTPException(status_code=404, detail="Image not found")
        
        # Start background processing
        task = generate_radiology_report.delay(image_id, report_text)
        
        return {
            "image_id": image_id,
            "task_id": task.id,
            "status": "processing",
            "message": "AI summarization started"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error starting summarization: {str(e)}")

@router.post("/match-image")
async def match_image_with_report(
    image_id: int = Form(...),
    findings_text: str = Form(...),
    db: Session = Depends(get_db)
):
    """Match image with findings using CLIP model"""
    try:
        # Verify image exists
        image = db.query(MedicalImage).filter(MedicalImage.id == image_id).first()
        if not image:
            raise HTTPException(status_code=404, detail="Image not found")
        
        # Start background processing
        task = match_image_with_findings.delay(image_id, findings_text)
        
        return {
            "image_id": image_id,
            "findings_text": findings_text,
            "task_id": task.id,
            "status": "processing",
            "message": "Image-text matching started"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error starting image matching: {str(e)}")

@router.get("/{report_id}/processing-status")
async def get_processing_status(report_id: int, db: Session = Depends(get_db)):
    """Get the processing status of a report"""
    report = db.query(RadiologyReport).filter(RadiologyReport.id == report_id).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    return {
        "report_id": report_id,
        "processing_status": report.processing_status,
        "ai_summary": report.ai_summary,
        "ai_findings": report.ai_findings,
        "ai_impression": report.ai_impression,
        "ai_recommendations": report.ai_recommendations,
        "ai_confidence": report.ai_confidence,
        "processing_time": report.processing_time,
        "processing_complete": report.processing_status == "completed"
    }

@router.delete("/{report_id}")
async def delete_report(report_id: int, db: Session = Depends(get_db)):
    """Delete a report"""
    report = db.query(RadiologyReport).filter(RadiologyReport.id == report_id).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    try:
        db.delete(report)
        db.commit()
        
        return {"message": "Report deleted successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting report: {str(e)}")

@router.get("/statistics/summary")
async def get_report_statistics(db: Session = Depends(get_db)):
    """Get report processing statistics"""
    try:
        total_reports = db.query(RadiologyReport).count()
        completed_reports = db.query(RadiologyReport).filter(RadiologyReport.processing_status == "completed").count()
        pending_reports = db.query(RadiologyReport).filter(RadiologyReport.processing_status == "pending").count()
        processing_reports = db.query(RadiologyReport).filter(RadiologyReport.processing_status == "processing").count()
        failed_reports = db.query(RadiologyReport).filter(RadiologyReport.processing_status == "failed").count()
        
        # Average processing time
        avg_processing_time = db.query(db.func.avg(RadiologyReport.processing_time)).filter(
            RadiologyReport.processing_time.isnot(None)
        ).scalar()
        
        # Average confidence
        avg_confidence = db.query(db.func.avg(RadiologyReport.ai_confidence)).filter(
            RadiologyReport.ai_confidence.isnot(None)
        ).scalar()
        
        return {
            "total_reports": total_reports,
            "completed_reports": completed_reports,
            "pending_reports": pending_reports,
            "processing_reports": processing_reports,
            "failed_reports": failed_reports,
            "completion_rate": (completed_reports / total_reports * 100) if total_reports > 0 else 0,
            "average_processing_time": float(avg_processing_time) if avg_processing_time else None,
            "average_confidence": float(avg_confidence) if avg_confidence else None
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting report statistics: {str(e)}")

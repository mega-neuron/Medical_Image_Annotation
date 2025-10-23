from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel

from app.database import get_db
from app.models import DatasetVersion, MedicalImage, Annotation
from app.services.lineage_service import LineageService
from app.tasks.report_generation import generate_dataset_version, generate_model_training_report

router = APIRouter()

class DatasetCreate(BaseModel):
    name: str
    description: Optional[str] = None
    image_ids: List[int]

class ModelTrainingCreate(BaseModel):
    model_name: str
    dataset_ids: List[int]
    training_parameters: Optional[Dict[str, Any]] = None

@router.post("/datasets")
async def create_dataset_version(
    dataset: DatasetCreate,
    created_by_id: int = Query(1),  # Default user, should be from auth
    db: Session = Depends(get_db)
):
    """Create a new dataset version with lineage tracking"""
    try:
        # Verify all images exist
        existing_images = db.query(MedicalImage).filter(MedicalImage.id.in_(dataset.image_ids)).all()
        if len(existing_images) != len(dataset.image_ids):
            missing_ids = set(dataset.image_ids) - {img.id for img in existing_images}
            raise HTTPException(status_code=404, detail=f"Images not found: {missing_ids}")
        
        # Start background processing
        task = generate_dataset_version.delay(dataset.name, dataset.image_ids, created_by_id)
        
        return {
            "dataset_name": dataset.name,
            "image_count": len(dataset.image_ids),
            "task_id": task.id,
            "status": "processing",
            "message": "Dataset version creation started"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating dataset version: {str(e)}")

@router.get("/datasets")
async def list_dataset_versions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """List dataset versions"""
    datasets = db.query(DatasetVersion).offset(skip).limit(limit).all()
    
    return {
        "datasets": [
            {
                "id": dataset.id,
                "name": dataset.name,
                "version": dataset.version,
                "description": dataset.description,
                "image_count": dataset.image_count,
                "annotation_count": dataset.annotation_count,
                "file_path": dataset.file_path,
                "created_by_id": dataset.created_by_id,
                "created_at": dataset.created_at
            }
            for dataset in datasets
        ],
        "total": db.query(DatasetVersion).count(),
        "skip": skip,
        "limit": limit
    }

@router.get("/datasets/{dataset_id}")
async def get_dataset_version(dataset_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a dataset version"""
    dataset = db.query(DatasetVersion).filter(DatasetVersion.id == dataset_id).first()
    
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    try:
        # Get lineage information
        lineage_service = LineageService()
        lineage_data = lineage_service.get_dataset_lineage(dataset_id)
        statistics = lineage_service.generate_dataset_statistics(dataset_id)
        
        return {
            "id": dataset.id,
            "name": dataset.name,
            "version": dataset.version,
            "description": dataset.description,
            "image_count": dataset.image_count,
            "annotation_count": dataset.annotation_count,
            "file_path": dataset.file_path,
            "created_by_id": dataset.created_by_id,
            "created_at": dataset.created_at,
            "lineage": lineage_data,
            "statistics": statistics
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting dataset details: {str(e)}")

@router.post("/models")
async def create_model_training(
    model_training: ModelTrainingCreate,
    db: Session = Depends(get_db)
):
    """Create model training with lineage tracking"""
    try:
        # Verify all datasets exist
        existing_datasets = db.query(DatasetVersion).filter(DatasetVersion.id.in_(model_training.dataset_ids)).all()
        if len(existing_datasets) != len(model_training.dataset_ids):
            missing_ids = set(model_training.dataset_ids) - {ds.id for ds in existing_datasets}
            raise HTTPException(status_code=404, detail=f"Datasets not found: {missing_ids}")
        
        # Start background processing
        task = generate_model_training_report.delay(
            model_training.model_name,
            model_training.dataset_ids
        )
        
        return {
            "model_name": model_training.model_name,
            "dataset_count": len(model_training.dataset_ids),
            "task_id": task.id,
            "status": "processing",
            "message": "Model training report generation started"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating model training: {str(e)}")

@router.get("/trace/{node_type}/{node_id}")
async def trace_data_lineage(
    node_type: str,
    node_id: int,
    db: Session = Depends(get_db)
):
    """Trace data lineage from a specific node"""
    try:
        lineage_service = LineageService()
        
        if node_type not in ["Image", "Dataset", "Annotation"]:
            raise HTTPException(status_code=400, detail="Invalid node type")
        
        lineage_data = lineage_service.trace_data_flow(node_id, node_type)
        
        if not lineage_data:
            raise HTTPException(status_code=404, detail=f"{node_type} not found")
        
        return {
            "node_type": node_type,
            "node_id": node_id,
            "lineage": lineage_data,
            "trace_timestamp": lineage_data.get('trace_timestamp')
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error tracing lineage: {str(e)}")

@router.get("/trace/image/{image_id}")
async def trace_image_lineage(image_id: int, db: Session = Depends(get_db)):
    """Trace lineage for a specific image"""
    try:
        # Verify image exists
        image = db.query(MedicalImage).filter(MedicalImage.id == image_id).first()
        if not image:
            raise HTTPException(status_code=404, detail="Image not found")
        
        lineage_service = LineageService()
        lineage_data = lineage_service.trace_data_flow(image_id, "Image")
        
        return {
            "image_id": image_id,
            "lineage": lineage_data,
            "image_info": {
                "filename": image.original_filename,
                "modality": image.modality,
                "body_part": image.body_part,
                "created_at": image.created_at
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error tracing image lineage: {str(e)}")

@router.get("/trace/dataset/{dataset_id}")
async def trace_dataset_lineage(dataset_id: int, db: Session = Depends(get_db)):
    """Trace lineage for a specific dataset"""
    try:
        # Verify dataset exists
        dataset = db.query(DatasetVersion).filter(DatasetVersion.id == dataset_id).first()
        if not dataset:
            raise HTTPException(status_code=404, detail="Dataset not found")
        
        lineage_service = LineageService()
        lineage_data = lineage_service.get_dataset_lineage(dataset_id)
        
        return {
            "dataset_id": dataset_id,
            "lineage": lineage_data,
            "dataset_info": {
                "name": dataset.name,
                "version": dataset.version,
                "image_count": dataset.image_count,
                "annotation_count": dataset.annotation_count,
                "created_at": dataset.created_at
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error tracing dataset lineage: {str(e)}")

@router.get("/statistics/overview")
async def get_lineage_statistics(db: Session = Depends(get_db)):
    """Get overall lineage statistics"""
    try:
        lineage_service = LineageService()
        
        # Get basic counts
        total_images = db.query(MedicalImage).count()
        total_annotations = db.query(Annotation).count()
        total_datasets = db.query(DatasetVersion).count()
        
        # Get AI vs human annotations
        ai_annotations = db.query(Annotation).filter(Annotation.is_ai_generated == True).count()
        human_annotations = total_annotations - ai_annotations
        
        return {
            "total_images": total_images,
            "total_annotations": total_annotations,
            "total_datasets": total_datasets,
            "ai_annotations": ai_annotations,
            "human_annotations": human_annotations,
            "ai_annotation_percentage": (ai_annotations / total_annotations * 100) if total_annotations > 0 else 0,
            "lineage_tracking_enabled": True,
            "neo4j_connected": lineage_service.driver is not None
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting lineage statistics: {str(e)}")

@router.get("/health")
async def check_lineage_health():
    """Check lineage system health"""
    try:
        lineage_service = LineageService()
        
        if not lineage_service.driver:
            return {
                "status": "unhealthy",
                "neo4j_connection": False,
                "message": "Neo4j connection not available"
            }
        
        # Test Neo4j connection
        with lineage_service.driver.session() as session:
            result = session.run("RETURN 1 as test")
            test_result = result.single()
            
            if test_result and test_result["test"] == 1:
                return {
                    "status": "healthy",
                    "neo4j_connection": True,
                    "message": "Lineage system operational"
                }
            else:
                return {
                    "status": "unhealthy",
                    "neo4j_connection": False,
                    "message": "Neo4j query test failed"
                }
                
    except Exception as e:
        return {
            "status": "unhealthy",
            "neo4j_connection": False,
            "message": f"Error checking lineage health: {str(e)}"
        }

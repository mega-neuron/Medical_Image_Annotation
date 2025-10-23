from celery import current_task
from app.celery_app import celery_app
from app.services.ai_service import AIService
from app.services.lineage_service import LineageService
from app.database import SessionLocal
from app.models import DatasetVersion, MedicalImage, Annotation
import logging

logger = logging.getLogger(__name__)

@celery_app.task(bind=True)
def generate_dataset_version(self, dataset_name: str, image_ids: list, created_by_id: int):
    """Generate a new dataset version with lineage tracking"""
    try:
        db = SessionLocal()
        
        # Create dataset version
        dataset_version = DatasetVersion(
            name=dataset_name,
            version=f"v{len(db.query(DatasetVersion).filter(DatasetVersion.name == dataset_name).all()) + 1}",
            description=f"Dataset version containing {len(image_ids)} images",
            image_count=len(image_ids),
            annotation_count=len(db.query(Annotation).filter(Annotation.image_id.in_(image_ids)).all()),
            created_by_id=created_by_id
        )
        db.add(dataset_version)
        db.commit()
        
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Creating dataset version'})
        
        # Initialize lineage service
        lineage_service = LineageService()
        
        # Track dataset lineage in Neo4j
        self.update_state(state='PROGRESS', meta={'current': 50, 'total': 100, 'status': 'Tracking data lineage'})
        lineage_service.create_dataset_lineage(
            dataset_id=dataset_version.id,
            dataset_name=dataset_name,
            version=dataset_version.version,
            image_ids=image_ids,
            created_by_id=created_by_id
        )
        
        # Generate dataset statistics
        self.update_state(state='PROGRESS', meta={'current': 75, 'total': 100, 'status': 'Generating statistics'})
        stats = lineage_service.generate_dataset_statistics(dataset_version.id)
        
        self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100, 'status': 'Dataset version created'})
        
        return {
            'status': 'completed',
            'dataset_id': dataset_version.id,
            'dataset_name': dataset_name,
            'version': dataset_version.version,
            'image_count': dataset_version.image_count,
            'annotation_count': dataset_version.annotation_count,
            'statistics': stats
        }
        
    except Exception as exc:
        logger.error(f"Error creating dataset version: {str(exc)}")
        self.update_state(state='FAILURE', meta={'error': str(exc)})
        raise exc
    finally:
        db.close()

@celery_app.task(bind=True)
def generate_model_training_report(self, model_name: str, dataset_ids: list):
    """Generate a report for model training with lineage"""
    try:
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Generating training report'})
        
        # Initialize services
        ai_service = AIService()
        lineage_service = LineageService()
        
        # Track model training lineage
        self.update_state(state='PROGRESS', meta={'current': 30, 'total': 100, 'status': 'Tracking model lineage'})
        model_lineage = lineage_service.create_model_lineage(
            model_name=model_name,
            dataset_ids=dataset_ids,
            training_parameters={}
        )
        
        # Generate training report
        self.update_state(state='PROGRESS', meta={'current': 60, 'total': 100, 'status': 'Generating report content'})
        report_content = ai_service.generate_model_training_report(
            model_name=model_name,
            dataset_ids=dataset_ids,
            lineage_data=model_lineage
        )
        
        self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100, 'status': 'Training report completed'})
        
        return {
            'status': 'completed',
            'model_name': model_name,
            'report_content': report_content,
            'lineage_id': model_lineage.get('id'),
            'datasets_used': dataset_ids
        }
        
    except Exception as exc:
        logger.error(f"Error generating training report: {str(exc)}")
        self.update_state(state='FAILURE', meta={'error': str(exc)})
        raise exc

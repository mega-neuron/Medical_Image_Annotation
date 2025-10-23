from celery import current_task
from app.celery_app import celery_app
from app.services.ai_service import AIService
from app.database import SessionLocal
from app.models import MedicalImage, Annotation
import logging

logger = logging.getLogger(__name__)

@celery_app.task(bind=True)
def analyze_ai_analysis(self, image_id: int):
    """Comprehensive AI analysis task"""
    try:
        db = SessionLocal()
        image = db.query(MedicalImage).filter(MedicalImage.id == image_id).first()
        
        if not image:
            raise ValueError(f"Image with id {image_id} not found")
        
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Starting comprehensive AI analysis'})
        
        # Initialize AI service
        ai_service = AIService()
        
        # Analyze image for abnormalities
        self.update_state(state='PROGRESS', meta={'current': 25, 'total': 100, 'status': 'Detecting abnormalities'})
        abnormalities = ai_service.detect_abnormalities(image.file_path)
        
        # Generate automatic annotations
        self.update_state(state='PROGRESS', meta={'current': 50, 'total': 100, 'status': 'Generating automatic annotations'})
        auto_annotations = ai_service.generate_annotations(image.file_path, abnormalities)
        
        # Create annotation records
        self.update_state(state='PROGRESS', meta={'current': 75, 'total': 100, 'status': 'Saving annotations'})
        for annotation_data in auto_annotations:
            annotation = Annotation(
                image_id=image_id,
                created_by_id=1,  # System user
                annotation_type=annotation_data['type'],
                coordinates=annotation_data['coordinates'],
                label=annotation_data['label'],
                description=annotation_data['description'],
                confidence=annotation_data['confidence'],
                is_ai_generated=True,
                status='draft'
            )
            db.add(annotation)
        
        db.commit()
        
        self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100, 'status': 'AI analysis completed'})
        
        return {
            'status': 'completed',
            'image_id': image_id,
            'abnormalities_detected': len(abnormalities),
            'annotations_created': len(auto_annotations)
        }
        
    except Exception as exc:
        logger.error(f"Error in AI analysis for image {image_id}: {str(exc)}")
        self.update_state(state='FAILURE', meta={'error': str(exc)})
        raise exc
    finally:
        db.close()

@celery_app.task(bind=True)
def batch_process_images(self, image_ids: list):
    """Process multiple images in batch"""
    try:
        total_images = len(image_ids)
        processed = 0
        
        for image_id in image_ids:
            try:
                # Process each image
                result = process_medical_image.delay(image_id)
                processed += 1
                
                self.update_state(
                    state='PROGRESS',
                    meta={
                        'current': int((processed / total_images) * 100),
                        'total': 100,
                        'status': f'Processed {processed}/{total_images} images',
                        'processed': processed,
                        'total_images': total_images
                    }
                )
                
            except Exception as e:
                logger.error(f"Error processing image {image_id}: {str(e)}")
                continue
        
        return {
            'status': 'completed',
            'total_images': total_images,
            'processed': processed,
            'failed': total_images - processed
        }
        
    except Exception as exc:
        logger.error(f"Error in batch processing: {str(exc)}")
        self.update_state(state='FAILURE', meta={'error': str(exc)})
        raise exc

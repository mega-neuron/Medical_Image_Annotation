from celery import current_task
from app.celery_app import celery_app
from app.services.ai_service import AIService
from app.services.clip_service import CLIPService
from app.database import SessionLocal
from app.models import MedicalImage, RadiologyReport
import logging

logger = logging.getLogger(__name__)

@celery_app.task(bind=True)
def process_medical_image(self, image_id: int):
    """Process a medical image with AI analysis"""
    try:
        db = SessionLocal()
        image = db.query(MedicalImage).filter(MedicalImage.id == image_id).first()
        
        if not image:
            raise ValueError(f"Image with id {image_id} not found")
        
        # Update task progress
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Starting image processing'})
        
        # Initialize AI services
        ai_service = AIService()
        clip_service = CLIPService()
        
        # Generate CLIP embeddings
        self.update_state(state='PROGRESS', meta={'current': 20, 'total': 100, 'status': 'Generating CLIP embeddings'})
        embeddings = clip_service.generate_embeddings(image.file_path)
        image.clip_embeddings = embeddings
        
        # Analyze image with AI
        self.update_state(state='PROGRESS', meta={'current': 50, 'total': 100, 'status': 'Analyzing image with AI'})
        analysis_result = ai_service.analyze_medical_image(image.file_path)
        
        # Update image with AI results
        image.ai_summary = analysis_result.get('summary', '')
        image.ai_findings = analysis_result.get('findings', {})
        image.ai_confidence = analysis_result.get('confidence', 0.0)
        
        # Save changes
        db.commit()
        
        self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100, 'status': 'Image processing completed'})
        
        return {
            'status': 'completed',
            'image_id': image_id,
            'ai_summary': image.ai_summary,
            'ai_findings': image.ai_findings,
            'ai_confidence': image.ai_confidence
        }
        
    except Exception as exc:
        logger.error(f"Error processing image {image_id}: {str(exc)}")
        self.update_state(state='FAILURE', meta={'error': str(exc)})
        raise exc
    finally:
        db.close()

@celery_app.task(bind=True)
def generate_radiology_report(self, image_id: int, report_text: str):
    """Generate AI summary for radiology report"""
    try:
        db = SessionLocal()
        
        # Create or update radiology report
        report = db.query(RadiologyReport).filter(RadiologyReport.image_id == image_id).first()
        if not report:
            report = RadiologyReport(image_id=image_id, original_text=report_text)
            db.add(report)
        
        report.original_text = report_text
        report.processing_status = 'processing'
        db.commit()
        
        # Update task progress
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Starting report analysis'})
        
        # Initialize AI service
        ai_service = AIService()
        
        # Generate AI summary
        self.update_state(state='PROGRESS', meta={'current': 30, 'total': 100, 'status': 'Generating AI summary'})
        summary_result = ai_service.summarize_radiology_report(report_text)
        
        # Extract findings
        self.update_state(state='PROGRESS', meta={'current': 60, 'total': 100, 'status': 'Extracting findings'})
        findings_result = ai_service.extract_findings(report_text)
        
        # Generate impression and recommendations
        self.update_state(state='PROGRESS', meta={'current': 80, 'total': 100, 'status': 'Generating impression and recommendations'})
        impression_result = ai_service.generate_impression(report_text)
        
        # Update report with AI results
        report.ai_summary = summary_result.get('summary', '')
        report.ai_findings = findings_result.get('findings', {})
        report.ai_impression = impression_result.get('impression', '')
        report.ai_recommendations = impression_result.get('recommendations', '')
        report.ai_confidence = summary_result.get('confidence', 0.0)
        report.processing_status = 'completed'
        
        db.commit()
        
        self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100, 'status': 'Report analysis completed'})
        
        return {
            'status': 'completed',
            'report_id': report.id,
            'ai_summary': report.ai_summary,
            'ai_findings': report.ai_findings,
            'ai_impression': report.ai_impression,
            'ai_recommendations': report.ai_recommendations
        }
        
    except Exception as exc:
        logger.error(f"Error generating report for image {image_id}: {str(exc)}")
        if 'report' in locals():
            report.processing_status = 'failed'
            db.commit()
        self.update_state(state='FAILURE', meta={'error': str(exc)})
        raise exc
    finally:
        db.close()

@celery_app.task(bind=True)
def match_image_with_findings(self, image_id: int, findings_text: str):
    """Match image with findings using CLIP model"""
    try:
        db = SessionLocal()
        image = db.query(MedicalImage).filter(MedicalImage.id == image_id).first()
        
        if not image:
            raise ValueError(f"Image with id {image_id} not found")
        
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Starting image-text matching'})
        
        # Initialize CLIP service
        clip_service = CLIPService()
        
        # Calculate similarity between image and text
        self.update_state(state='PROGRESS', meta={'current': 50, 'total': 100, 'status': 'Calculating similarity'})
        similarity_score = clip_service.calculate_similarity(image.file_path, findings_text)
        
        self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100, 'status': 'Matching completed'})
        
        return {
            'status': 'completed',
            'image_id': image_id,
            'similarity_score': similarity_score,
            'match_confidence': 'high' if similarity_score > 0.7 else 'medium' if similarity_score > 0.5 else 'low'
        }
        
    except Exception as exc:
        logger.error(f"Error matching image {image_id} with findings: {str(exc)}")
        self.update_state(state='FAILURE', meta={'error': str(exc)})
        raise exc
    finally:
        db.close()

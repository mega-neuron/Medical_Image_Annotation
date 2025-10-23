from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    role = Column(String, default="radiologist")  # radiologist, admin, etc.
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    images = relationship("MedicalImage", back_populates="uploaded_by")
    annotations = relationship("Annotation", back_populates="created_by")

class MedicalImage(Base):
    __tablename__ = "medical_images"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer)
    mime_type = Column(String)
    image_width = Column(Integer)
    image_height = Column(Integer)
    modality = Column(String)  # CT, MRI, X-ray, etc.
    body_part = Column(String)  # chest, brain, abdomen, etc.
    study_date = Column(DateTime)
    patient_id = Column(String, index=True)  # anonymized
    study_id = Column(String, index=True)
    series_id = Column(String, index=True)
    instance_id = Column(String, index=True)
    
    # AI Analysis Results
    ai_summary = Column(Text)
    ai_findings = Column(JSON)
    ai_confidence = Column(Float)
    clip_embeddings = Column(JSON)  # Store CLIP embeddings
    
    # Metadata
    uploaded_by_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    uploaded_by = relationship("User", back_populates="images")
    annotations = relationship("Annotation", back_populates="image")

class Annotation(Base):
    __tablename__ = "annotations"
    
    id = Column(Integer, primary_key=True, index=True)
    image_id = Column(Integer, ForeignKey("medical_images.id"), nullable=False)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Annotation Data
    annotation_type = Column(String, nullable=False)  # bounding_box, polygon, point, etc.
    coordinates = Column(JSON, nullable=False)  # Store annotation coordinates
    label = Column(String, nullable=False)
    description = Column(Text)
    confidence = Column(Float)
    
    # Status
    status = Column(String, default="draft")  # draft, reviewed, approved
    is_ai_generated = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    reviewed_at = Column(DateTime(timezone=True))
    
    # Relationships
    image = relationship("MedicalImage", back_populates="annotations")
    created_by = relationship("User", back_populates="annotations")

class RadiologyReport(Base):
    __tablename__ = "radiology_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    image_id = Column(Integer, ForeignKey("medical_images.id"), nullable=False)
    
    # Report Content
    original_text = Column(Text, nullable=False)
    ai_summary = Column(Text)
    ai_findings = Column(JSON)
    ai_impression = Column(Text)
    ai_recommendations = Column(Text)
    
    # AI Processing Status
    processing_status = Column(String, default="pending")  # pending, processing, completed, failed
    ai_confidence = Column(Float)
    processing_time = Column(Float)  # seconds
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    image = relationship("MedicalImage")

class DatasetVersion(Base):
    __tablename__ = "dataset_versions"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    version = Column(String, nullable=False)
    description = Column(Text)
    
    # Dataset Contents
    image_count = Column(Integer, default=0)
    annotation_count = Column(Integer, default=0)
    file_path = Column(String)  # Path to dataset file/archive
    
    # Metadata
    created_by_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    created_by = relationship("User")

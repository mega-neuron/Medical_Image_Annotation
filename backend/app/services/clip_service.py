import torch
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import numpy as np
from typing import List, Dict, Any, Union
import logging
from app.config import settings

logger = logging.getLogger(__name__)

class CLIPService:
    def __init__(self):
        self.model_name = settings.CLIP_MODEL_NAME
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        try:
            self.model = CLIPModel.from_pretrained(self.model_name)
            self.processor = CLIPProcessor.from_pretrained(self.model_name)
            self.model.to(self.device)
            logger.info(f"CLIP model loaded: {self.model_name} on {self.device}")
        except Exception as e:
            logger.error(f"Error loading CLIP model: {str(e)}")
            self.model = None
            self.processor = None
    
    def generate_embeddings(self, image_path: str) -> List[float]:
        """Generate CLIP embeddings for an image"""
        try:
            if not self.model or not self.processor:
                return self._mock_embeddings()
            
            # Load and preprocess image
            image = Image.open(image_path).convert("RGB")
            inputs = self.processor(images=image, return_tensors="pt", padding=True)
            
            # Move to device
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Generate embeddings
            with torch.no_grad():
                image_features = self.model.get_image_features(**inputs)
                embeddings = image_features.cpu().numpy().flatten().tolist()
            
            return embeddings
            
        except Exception as e:
            logger.error(f"Error generating CLIP embeddings: {str(e)}")
            return self._mock_embeddings()
    
    def calculate_similarity(self, image_path: str, text: str) -> float:
        """Calculate similarity between image and text using CLIP"""
        try:
            if not self.model or not self.processor:
                return self._mock_similarity()
            
            # Load and preprocess image
            image = Image.open(image_path).convert("RGB")
            
            # Process image and text
            inputs = self.processor(
                text=[text],
                images=image,
                return_tensors="pt",
                padding=True
            )
            
            # Move to device
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Get features
            with torch.no_grad():
                image_features = self.model.get_image_features(inputs["pixel_values"])
                text_features = self.model.get_text_features(inputs["input_ids"])
                
                # Normalize features
                image_features = image_features / image_features.norm(dim=-1, keepdim=True)
                text_features = text_features / text_features.norm(dim=-1, keepdim=True)
                
                # Calculate similarity
                similarity = torch.cosine_similarity(image_features, text_features, dim=-1)
                similarity_score = similarity.item()
            
            return similarity_score
            
        except Exception as e:
            logger.error(f"Error calculating similarity: {str(e)}")
            return self._mock_similarity()
    
    def find_similar_images(self, query_text: str, image_embeddings: Dict[int, List[float]], top_k: int = 5) -> List[Dict[str, Any]]:
        """Find similar images based on text query"""
        try:
            if not self.model or not self.processor:
                return self._mock_similar_images(query_text, top_k)
            
            # Generate text embedding
            inputs = self.processor(text=[query_text], return_tensors="pt", padding=True)
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            with torch.no_grad():
                text_features = self.model.get_text_features(**inputs)
                text_features = text_features / text_features.norm(dim=-1, keepdim=True)
            
            # Calculate similarities
            similarities = []
            for image_id, image_embedding in image_embeddings.items():
                image_tensor = torch.tensor(image_embedding).unsqueeze(0).to(self.device)
                image_tensor = image_tensor / image_tensor.norm(dim=-1, keepdim=True)
                
                similarity = torch.cosine_similarity(text_features, image_tensor, dim=-1).item()
                similarities.append({
                    'image_id': image_id,
                    'similarity': similarity
                })
            
            # Sort by similarity and return top_k
            similarities.sort(key=lambda x: x['similarity'], reverse=True)
            return similarities[:top_k]
            
        except Exception as e:
            logger.error(f"Error finding similar images: {str(e)}")
            return self._mock_similar_images(query_text, top_k)
    
    def batch_process_images(self, image_paths: List[str]) -> Dict[str, List[float]]:
        """Process multiple images in batch for efficiency"""
        try:
            if not self.model or not self.processor:
                return {path: self._mock_embeddings() for path in image_paths}
            
            embeddings = {}
            batch_size = settings.BATCH_SIZE
            
            for i in range(0, len(image_paths), batch_size):
                batch_paths = image_paths[i:i + batch_size]
                batch_images = []
                
                # Load batch of images
                for path in batch_paths:
                    try:
                        image = Image.open(path).convert("RGB")
                        batch_images.append(image)
                    except Exception as e:
                        logger.error(f"Error loading image {path}: {str(e)}")
                        batch_images.append(None)
                
                # Process batch
                valid_images = [img for img in batch_images if img is not None]
                if valid_images:
                    inputs = self.processor(images=valid_images, return_tensors="pt", padding=True)
                    inputs = {k: v.to(self.device) for k, v in inputs.items()}
                    
                    with torch.no_grad():
                        image_features = self.model.get_image_features(**inputs)
                        batch_embeddings = image_features.cpu().numpy()
                    
                    # Map embeddings back to paths
                    valid_idx = 0
                    for j, path in enumerate(batch_paths):
                        if batch_images[j] is not None:
                            embeddings[path] = batch_embeddings[valid_idx].flatten().tolist()
                            valid_idx += 1
                        else:
                            embeddings[path] = self._mock_embeddings()
            
            return embeddings
            
        except Exception as e:
            logger.error(f"Error in batch processing: {str(e)}")
            return {path: self._mock_embeddings() for path in image_paths}
    
    def _mock_embeddings(self) -> List[float]:
        """Generate mock embeddings when CLIP is not available"""
        return np.random.randn(512).tolist()
    
    def _mock_similarity(self) -> float:
        """Generate mock similarity score"""
        return np.random.uniform(0.3, 0.9)
    
    def _mock_similar_images(self, query_text: str, top_k: int) -> List[Dict[str, Any]]:
        """Generate mock similar images results"""
        return [
            {'image_id': i, 'similarity': np.random.uniform(0.5, 0.9)}
            for i in range(top_k)
        ]

from neo4j import GraphDatabase
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
from app.config import settings

logger = logging.getLogger(__name__)

class LineageService:
    def __init__(self):
        self.driver = None
        try:
            self.driver = GraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
            logger.info("Connected to Neo4j database")
        except Exception as e:
            logger.error(f"Error connecting to Neo4j: {str(e)}")
    
    def close(self):
        """Close the Neo4j driver"""
        if self.driver:
            self.driver.close()
    
    def create_dataset_lineage(self, dataset_id: int, dataset_name: str, version: str, 
                             image_ids: List[int], created_by_id: int) -> Dict[str, Any]:
        """Create data lineage tracking for a dataset"""
        try:
            with self.driver.session() as session:
                # Create dataset node
                result = session.run("""
                    CREATE (d:Dataset {
                        id: $dataset_id,
                        name: $dataset_name,
                        version: $version,
                        created_at: datetime(),
                        created_by: $created_by_id,
                        image_count: $image_count
                    })
                    RETURN d
                """, dataset_id=dataset_id, dataset_name=dataset_name, version=version,
                    created_by_id=created_by_id, image_count=len(image_ids))
                
                dataset_node = result.single()["d"]
                
                # Create image nodes and relationships
                for image_id in image_ids:
                    session.run("""
                        MERGE (i:Image {id: $image_id})
                        MERGE (d:Dataset {id: $dataset_id})
                        CREATE (d)-[:CONTAINS]->(i)
                    """, image_id=image_id, dataset_id=dataset_id)
                
                # Create user relationship
                session.run("""
                    MERGE (u:User {id: $user_id})
                    MERGE (d:Dataset {id: $dataset_id})
                    CREATE (u)-[:CREATED]->(d)
                """, user_id=created_by_id, dataset_id=dataset_id)
                
                return {
                    'id': dataset_id,
                    'name': dataset_name,
                    'version': version,
                    'image_count': len(image_ids)
                }
                
        except Exception as e:
            logger.error(f"Error creating dataset lineage: {str(e)}")
            return {}
    
    def create_model_lineage(self, model_name: str, dataset_ids: List[int], 
                           training_parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Create model training lineage"""
        try:
            with self.driver.session() as session:
                # Create model node
                result = session.run("""
                    CREATE (m:Model {
                        name: $model_name,
                        created_at: datetime(),
                        training_parameters: $params
                    })
                    RETURN m
                """, model_name=model_name, params=training_parameters)
                
                model_node = result.single()["m"]
                
                # Create relationships to datasets
                for dataset_id in dataset_ids:
                    session.run("""
                        MERGE (d:Dataset {id: $dataset_id})
                        MERGE (m:Model {name: $model_name})
                        CREATE (m)-[:TRAINED_ON]->(d)
                    """, dataset_id=dataset_id, model_name=model_name)
                
                return {
                    'id': model_node['name'],
                    'name': model_name,
                    'datasets_used': dataset_ids
                }
                
        except Exception as e:
            logger.error(f"Error creating model lineage: {str(e)}")
            return {}
    
    def track_annotation_lineage(self, annotation_id: int, image_id: int, 
                                user_id: int, is_ai_generated: bool) -> None:
        """Track annotation creation lineage"""
        try:
            with self.driver.session() as session:
                session.run("""
                    MERGE (a:Annotation {id: $annotation_id})
                    MERGE (i:Image {id: $image_id})
                    MERGE (u:User {id: $user_id})
                    
                    CREATE (a)-[:ANNOTATES]->(i)
                    CREATE (u)-[:CREATED]->(a)
                    
                    SET a.is_ai_generated = $is_ai_generated,
                        a.created_at = datetime()
                """, annotation_id=annotation_id, image_id=image_id,
                    user_id=user_id, is_ai_generated=is_ai_generated)
                
        except Exception as e:
            logger.error(f"Error tracking annotation lineage: {str(e)}")
    
    def get_dataset_lineage(self, dataset_id: int) -> Dict[str, Any]:
        """Get complete lineage for a dataset"""
        try:
            with self.driver.session() as session:
                # Get dataset and its images
                result = session.run("""
                    MATCH (d:Dataset {id: $dataset_id})
                    OPTIONAL MATCH (d)-[:CONTAINS]->(i:Image)
                    OPTIONAL MATCH (d)<-[:TRAINED_ON]-(m:Model)
                    RETURN d, collect(i) as images, collect(m) as models
                """, dataset_id=dataset_id)
                
                record = result.single()
                if not record:
                    return {}
                
                dataset = record["d"]
                images = record["images"]
                models = record["models"]
                
                return {
                    'dataset': dict(dataset),
                    'images': [dict(img) for img in images if img],
                    'models_using': [dict(model) for model in models if model],
                    'lineage_depth': len(images)
                }
                
        except Exception as e:
            logger.error(f"Error getting dataset lineage: {str(e)}")
            return {}
    
    def get_model_lineage(self, model_name: str) -> Dict[str, Any]:
        """Get complete lineage for a model"""
        try:
            with self.driver.session() as session:
                result = session.run("""
                    MATCH (m:Model {name: $model_name})
                    OPTIONAL MATCH (m)-[:TRAINED_ON]->(d:Dataset)
                    OPTIONAL MATCH (d)-[:CONTAINS]->(i:Image)
                    RETURN m, collect(DISTINCT d) as datasets, collect(DISTINCT i) as images
                """, model_name=model_name)
                
                record = result.single()
                if not record:
                    return {}
                
                model = record["m"]
                datasets = record["datasets"]
                images = record["images"]
                
                return {
                    'model': dict(model),
                    'datasets_used': [dict(d) for d in datasets if d],
                    'total_images': len([img for img in images if img]),
                    'lineage_completeness': 'complete' if datasets else 'incomplete'
                }
                
        except Exception as e:
            logger.error(f"Error getting model lineage: {str(e)}")
            return {}
    
    def generate_dataset_statistics(self, dataset_id: int) -> Dict[str, Any]:
        """Generate comprehensive statistics for a dataset"""
        try:
            with self.driver.session() as session:
                # Get basic statistics
                result = session.run("""
                    MATCH (d:Dataset {id: $dataset_id})
                    OPTIONAL MATCH (d)-[:CONTAINS]->(i:Image)
                    OPTIONAL MATCH (i)<-[:ANNOTATES]-(a:Annotation)
                    RETURN 
                        d.image_count as total_images,
                        count(DISTINCT i) as actual_images,
                        count(DISTINCT a) as total_annotations,
                        count(DISTINCT CASE WHEN a.is_ai_generated THEN a END) as ai_annotations
                """, dataset_id=dataset_id)
                
                stats = result.single()
                
                # Get annotation distribution
                annotation_result = session.run("""
                    MATCH (d:Dataset {id: $dataset_id})-[:CONTAINS]->(i:Image)<-[:ANNOTATES]-(a:Annotation)
                    RETURN a.label as label, count(a) as count
                    ORDER BY count DESC
                """, dataset_id=dataset_id)
                
                annotation_distribution = [
                    {'label': record['label'], 'count': record['count']}
                    for record in annotation_result
                ]
                
                return {
                    'total_images': stats['total_images'],
                    'actual_images': stats['actual_images'],
                    'total_annotations': stats['total_annotations'],
                    'ai_annotations': stats['ai_annotations'],
                    'human_annotations': stats['total_annotations'] - stats['ai_annotations'],
                    'annotation_distribution': annotation_distribution,
                    'annotation_coverage': stats['total_annotations'] / max(stats['actual_images'], 1)
                }
                
        except Exception as e:
            logger.error(f"Error generating dataset statistics: {str(e)}")
            return {}
    
    def trace_data_flow(self, start_node_id: int, node_type: str) -> Dict[str, Any]:
        """Trace data flow from a starting node"""
        try:
            with self.driver.session() as session:
                if node_type == "Image":
                    result = session.run("""
                        MATCH (i:Image {id: $node_id})
                        OPTIONAL MATCH (i)<-[:ANNOTATES]-(a:Annotation)
                        OPTIONAL MATCH (i)<-[:CONTAINS]-(d:Dataset)
                        OPTIONAL MATCH (d)<-[:TRAINED_ON]-(m:Model)
                        RETURN i, collect(DISTINCT a) as annotations, 
                               collect(DISTINCT d) as datasets, 
                               collect(DISTINCT m) as models
                    """, node_id=start_node_id)
                
                elif node_type == "Dataset":
                    result = session.run("""
                        MATCH (d:Dataset {id: $node_id})
                        OPTIONAL MATCH (d)-[:CONTAINS]->(i:Image)
                        OPTIONAL MATCH (d)<-[:TRAINED_ON]-(m:Model)
                        RETURN d, collect(DISTINCT i) as images, 
                               collect(DISTINCT m) as models
                    """, node_id=start_node_id)
                
                else:
                    return {}
                
                record = result.single()
                if not record:
                    return {}
                
                return {
                    'node': dict(record[0]),
                    'connections': {
                        key: [dict(item) for item in value if item]
                        for key, value in record.items()
                        if key != record[0]
                    },
                    'trace_timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Error tracing data flow: {str(e)}")
            return {}

from typing import List, Dict, Any
import json


class EntityExtractor:
    """Extract and categorize CAD entities"""
    
    def __init__(self, entities: List[Dict[str, Any]]):
        self.entities = entities
        self.categorized = {}
        
    def categorize(self) -> Dict[str, List[Dict[str, Any]]]:
        """Categorize entities by type"""
        self.categorized = {}
        
        for entity in self.entities:
            entity_type = entity.get("type", "UNKNOWN")
            if entity_type not in self.categorized:
                self.categorized[entity_type] = []
            self.categorized[entity_type].append(entity)
        
        return self.categorized
    
    def get_by_type(self, entity_type: str) -> List[Dict[str, Any]]:
        """Get entities of specific type"""
        return self.categorized.get(entity_type, [])
    
    def get_by_layer(self, layer: str) -> List[Dict[str, Any]]:
        """Get entities on specific layer"""
        return [e for e in self.entities if e.get("layer") == layer]
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of all entities"""
        summary = {
            "total_count": len(self.entities),
            "by_type": {},
            "by_layer": {}
        }
        
        # Count by type
        for entity_type, entities in self.categorized.items():
            summary["by_type"][entity_type] = len(entities)
        
        # Count by layer
        layers = {}
        for entity in self.entities:
            layer = entity.get("layer", "Unknown")
            layers[layer] = layers.get(layer, 0) + 1
        summary["by_layer"] = layers
        
        return summary

import ezdxf
from typing import List, Dict, Any
from collections import defaultdict


class DXFReader:
    """Read and parse DXF files"""
    
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.doc = None
        self.modelspace = None
        
    def load(self) -> bool:
        """Load DXF file"""
        try:
            self.doc = ezdxf.readfile(self.filepath)
            self.modelspace = self.doc.modelspace()
            return True
        except Exception as e:
            print(f"Error loading DXF: {e}")
            return False
    
    def get_layers(self) -> List[str]:
        """Get all layer names"""
        if not self.doc:
            return []
        return [layer.dxf.name for layer in self.doc.layers]
    
    def get_entities(self) -> List[Dict[str, Any]]:
        """Get all entities with their properties"""
        if not self.modelspace:
            return []
        
        entities = []
        for entity in self.modelspace:
            entity_data = {
                "type": entity.dxftype(),
                "layer": entity.dxf.layer,
                "handle": entity.dxf.handle,
            }
            
            # Extract specific properties based on entity type
            if entity.dxftype() == "LINE":
                entity_data["start"] = list(entity.dxf.start)
                entity_data["end"] = list(entity.dxf.end)
                entity_data["length"] = self._calculate_length(entity.dxf.start, entity.dxf.end)
            elif entity.dxftype() == "CIRCLE":
                entity_data["center"] = list(entity.dxf.center)
                entity_data["radius"] = entity.dxf.radius
            elif entity.dxftype() == "ARC":
                entity_data["center"] = list(entity.dxf.center)
                entity_data["radius"] = entity.dxf.radius
                entity_data["start_angle"] = entity.dxf.start_angle
                entity_data["end_angle"] = entity.dxf.end_angle
            elif entity.dxftype() == "POLYLINE" or entity.dxftype() == "LWPOLYLINE":
                points = [list(point) for point in entity.get_points()]
                entity_data["points"] = points
                entity_data["perimeter"] = self._calculate_perimeter(points)
            elif entity.dxftype() == "TEXT" or entity.dxftype() == "MTEXT":
                entity_data["text"] = entity.dxf.text
                entity_data["position"] = list(entity.dxf.insert)
            elif entity.dxftype() == "DIMENSION":
                entity_data["definition_points"] = [list(p) for p in entity.definition_points()]
            
            entities.append(entity_data)
        
        return entities
    
    def _calculate_length(self, start, end) -> float:
        """Calculate distance between two points"""
        return ((end[0] - start[0])**2 + (end[1] - start[1])**2)**0.5
    
    def _calculate_perimeter(self, points: List[List[float]]) -> float:
        """Calculate perimeter from points"""
        if len(points) < 2:
            return 0.0
        
        perimeter = 0.0
        for i in range(len(points)):
            p1 = points[i]
            p2 = points[(i + 1) % len(points)]
            perimeter += self._calculate_length(p1, p2)
        
        return perimeter
    
    def get_entity_count(self) -> int:
        """Get total entity count"""
        if not self.modelspace:
            return 0
        return len(list(self.modelspace))
    
    def close(self):
        """Close the document"""
        if self.doc:
            self.doc.close()

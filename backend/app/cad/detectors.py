from typing import List, Dict, Any
from .dxf_reader import DXFReader


class WallDetector:
    """Detect walls from CAD entities"""
    
    def __init__(self, entities: List[Dict[str, Any]]):
        self.entities = entities
        self.walls = []
        
    def detect(self) -> List[Dict[str, Any]]:
        """Detect walls from lines and polylines"""
        self.walls = []
        
        # Filter wall-like entities (lines and polylines on wall layers)
        wall_keywords = ["wall", "partition", "dividing"]
        
        for entity in self.entities:
            layer_lower = entity.get("layer", "").lower()
            
            # Check if entity is on a wall layer
            is_wall_layer = any(keyword in layer_lower for keyword in wall_keywords)
            
            if entity["type"] in ["LINE", "LWPOLYLINE", "POLYLINE"]:
                if is_wall_layer or self._is_wall_by_properties(entity):
                    self.walls.append(entity)
        
        return self.walls
    
    def _is_wall_by_properties(self, entity: Dict[str, Any]) -> bool:
        """Determine if entity is a wall based on properties"""
        # Lines with significant length could be walls
        if entity["type"] == "LINE":
            length = entity.get("length", 0)
            if length > 0.5:  # Minimum wall length threshold
                return True
        
        # Polylines forming closed shapes could be wall outlines
        if entity["type"] in ["LWPOLYLINE", "POLYLINE"]:
            points = entity.get("points", [])
            if len(points) >= 4:
                return True
        
        return False
    
    def get_wall_count(self) -> int:
        """Get total wall count"""
        return len(self.walls)
    
    def get_total_wall_length(self) -> float:
        """Calculate total wall length"""
        total = 0.0
        
        for wall in self.walls:
            if wall["type"] == "LINE":
                total += wall.get("length", 0)
            elif wall["type"] in ["LWPOLYLINE", "POLYLINE"]:
                total += wall.get("perimeter", 0)
        
        return total


class RoomDetector:
    """Detect rooms from CAD entities"""
    
    def __init__(self, entities: List[Dict[str, Any]]):
        self.entities = entities
        self.rooms = []
        
    def detect(self) -> List[Dict[str, Any]]:
        """Detect rooms from closed polylines"""
        self.rooms = []
        
        room_keywords = ["room", "space", "area", "zone"]
        
        for entity in self.entities:
            layer_lower = entity.get("layer", "").lower()
            is_room_layer = any(keyword in layer_lower for keyword in room_keywords)
            
            # Look for closed polylines (rooms)
            if entity["type"] in ["LWPOLYLINE", "POLYLINE"]:
                points = entity.get("points", [])
                if len(points) >= 3 and self._is_closed(points):
                    area = self._calculate_area(points)
                    if area > 1.0:  # Minimum room area threshold
                        room_data = {
                            **entity,
                            "area": area,
                            "perimeter": entity.get("perimeter", 0),
                            "is_room_layer": is_room_layer
                        }
                        self.rooms.append(room_data)
        
        return self.rooms
    
    def _is_closed(self, points: List[List[float]]) -> bool:
        """Check if polyline is closed"""
        if len(points) < 3:
            return False
        
        # Check if first and last points are the same
        tolerance = 0.01
        return (abs(points[0][0] - points[-1][0]) < tolerance and 
                abs(points[0][1] - points[-1][1]) < tolerance)
    
    def _calculate_area(self, points: List[List[float]]) -> float:
        """Calculate area using shoelace formula"""
        n = len(points)
        if n < 3:
            return 0.0
        
        area = 0.0
        for i in range(n):
            j = (i + 1) % n
            area += points[i][0] * points[j][1]
            area -= points[j][0] * points[i][1]
        
        return abs(area) / 2.0
    
    def get_room_count(self) -> int:
        """Get total room count"""
        return len(self.rooms)
    
    def get_total_area(self) -> float:
        """Get total room area"""
        return sum(room.get("area", 0) for room in self.rooms)

from typing import List, Dict, Any
from .dxf_reader import DXFReader
from .entity_extractor import EntityExtractor
from .detectors import WallDetector, RoomDetector


class CADEngine:
    """Main CAD processing engine"""
    
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.reader = DXFReader(filepath)
        self.entities = []
        self.layers = []
        self.walls = []
        self.rooms = []
        
    def process(self) -> Dict[str, Any]:
        """Process CAD file and extract all information"""
        # Load DXF file
        if not self.reader.load():
            return {"error": "Failed to load DXF file"}
        
        # Extract basic information
        self.layers = self.reader.get_layers()
        self.entities = self.reader.get_entities()
        entity_count = self.reader.get_entity_count()
        
        # Process entities
        extractor = EntityExtractor(self.entities)
        extractor.categorize()
        entity_summary = extractor.get_summary()
        
        # Detect walls
        wall_detector = WallDetector(self.entities)
        self.walls = wall_detector.detect()
        wall_count = wall_detector.get_wall_count()
        total_wall_length = wall_detector.get_total_wall_length()
        
        # Detect rooms
        room_detector = RoomDetector(self.entities)
        self.rooms = room_detector.detect()
        room_count = room_detector.get_room_count()
        total_area = room_detector.get_total_area()
        
        # Calculate total perimeter from rooms
        total_perimeter = sum(room.get("perimeter", 0) for room in self.rooms)
        
        # Close the reader
        self.reader.close()
        
        return {
            "layers": self.layers,
            "entities": self.entities,
            "entity_count": entity_count,
            "entity_summary": entity_summary,
            "wall_count": wall_count,
            "total_wall_length": total_wall_length,
            "room_count": room_count,
            "total_area": total_area,
            "total_perimeter": total_perimeter,
            "walls": self.walls,
            "rooms": self.rooms
        }
    
    def get_analysis_summary(self) -> Dict[str, Any]:
        """Get a summary of the analysis"""
        return {
            "layers": self.layers,
            "entity_count": len(self.entities),
            "wall_count": len(self.walls),
            "room_count": len(self.rooms),
            "total_area": sum(r.get("area", 0) for r in self.rooms),
            "total_perimeter": sum(r.get("perimeter", 0) for r in self.rooms)
        }

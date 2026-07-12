from typing import List, Dict, Any
import pandas as pd
from datetime import datetime


class QuantityCalculator:
    """Calculate quantities from CAD analysis"""
    
    # Default rates for materials (can be customized)
    DEFAULT_RATES = {
        "brick": {"unit": "sqft", "rate": 85.0},
        "concrete": {"unit": "cuft", "rate": 120.0},
        "steel": {"unit": "kg", "rate": 65.0},
        "cement": {"unit": "bag", "rate": 350.0},
        "sand": {"unit": "cuft", "rate": 45.0},
        "aggregate": {"unit": "cuft", "rate": 55.0},
        "paint": {"unit": "litre", "rate": 180.0},
        "tile": {"unit": "sqft", "rate": 45.0},
        "wood": {"unit": "sqft", "rate": 95.0},
        "glass": {"unit": "sqft", "rate": 150.0},
    }
    
    LABOUR_RATES = {
        "masonry": {"unit": "sqft", "rate": 35.0},
        "concreting": {"unit": "cuft", "rate": 25.0},
        "plastering": {"unit": "sqft", "rate": 18.0},
        "painting": {"unit": "sqft", "rate": 12.0},
        "tiling": {"unit": "sqft", "rate": 22.0},
        "carpentry": {"unit": "sqft", "rate": 45.0},
    }
    
    def __init__(self, cad_analysis: Dict[str, Any]):
        self.cad_analysis = cad_analysis
        self.materials = []
        self.labour = []
        self.equipment = []
        
    def calculate_materials(self) -> List[Dict[str, Any]]:
        """Calculate material quantities from CAD data"""
        self.materials = []
        
        wall_length = self.cad_analysis.get("total_wall_length", 0)
        total_area = self.cad_analysis.get("total_area", 0)
        room_count = self.cad_analysis.get("room_count", 0)
        
        # Assume standard wall height of 10 feet
        wall_height = 10.0
        wall_area = wall_length * wall_height
        
        # Brick calculation (assuming 9 inch thick wall)
        brick_volume = wall_area * 0.75  # cubic feet
        brick_count = brick_volume * 14  # approx bricks per cuft
        self.materials.append({
            "item_name": "Bricks",
            "description": "Standard clay bricks for masonry",
            "quantity": round(brick_count, 2),
            "unit": "nos",
            "rate": 8.0,
            "category": "material"
        })
        
        # Cement calculation
        cement_bags = brick_count / 500  # Approx 1 bag per 500 bricks
        self.materials.append({
            "item_name": "Cement",
            "description": "OPC 53 Grade cement",
            "quantity": round(cement_bags, 2),
            "unit": "bags",
            "rate": 350.0,
            "category": "material"
        })
        
        # Sand calculation
        sand_volume = brick_volume * 0.3  # Sand volume
        self.materials.append({
            "item_name": "Sand",
            "description": "River sand for masonry",
            "quantity": round(sand_volume, 2),
            "unit": "cuft",
            "rate": 45.0,
            "category": "material"
        })
        
        # Concrete for foundation (assume 10% of wall length)
        concrete_volume = wall_length * 0.5 * 0.5  # Foundation dimensions
        self.materials.append({
            "item_name": "Concrete",
            "description": "M20 grade concrete for foundation",
            "quantity": round(concrete_volume, 2),
            "unit": "cuft",
            "rate": 120.0,
            "category": "material"
        })
        
        # Steel reinforcement
        steel_weight = concrete_volume * 0.08  # Approx steel per cuft
        self.materials.append({
            "item_name": "Steel",
            "description": "TMT bars for reinforcement",
            "quantity": round(steel_weight, 2),
            "unit": "kg",
            "rate": 65.0,
            "category": "material"
        })
        
        # Paint calculation
        paint_area = wall_area * 2  # Both sides
        paint_litres = paint_area / 250  # Coverage per litre
        self.materials.append({
            "item_name": "Paint",
            "description": "Premium emulsion paint",
            "quantity": round(paint_litres, 2),
            "unit": "litres",
            "rate": 180.0,
            "category": "material"
        })
        
        # Floor tiles
        self.materials.append({
            "item_name": "Floor Tiles",
            "description": "Ceramic floor tiles",
            "quantity": round(total_area * 1.1, 2),  # 10% wastage
            "unit": "sqft",
            "rate": 45.0,
            "category": "material"
        })
        
        # Update totals
        for item in self.materials:
            item["total"] = round(item["quantity"] * item["rate"], 2)
        
        return self.materials
    
    def calculate_labour(self) -> List[Dict[str, Any]]:
        """Calculate labour costs"""
        self.labour = []
        
        wall_length = self.cad_analysis.get("total_wall_length", 0)
        total_area = self.cad_analysis.get("total_area", 0)
        wall_height = 10.0
        wall_area = wall_length * wall_height
        
        # Masonry labour
        self.labour.append({
            "item_name": "Masonry Labour",
            "description": "Skilled masons for brickwork",
            "quantity": round(wall_area, 2),
            "unit": "sqft",
            "rate": 35.0,
            "category": "labour"
        })
        
        # Plastering labour
        self.labour.append({
            "item_name": "Plastering Labour",
            "description": "Wall plastering work",
            "quantity": round(wall_area * 2, 2),
            "unit": "sqft",
            "rate": 18.0,
            "category": "labour"
        })
        
        # Painting labour
        self.labour.append({
            "item_name": "Painting Labour",
            "description": "Interior and exterior painting",
            "quantity": round(wall_area * 2, 2),
            "unit": "sqft",
            "rate": 12.0,
            "category": "labour"
        })
        
        # Tiling labour
        self.labour.append({
            "item_name": "Tiling Labour",
            "description": "Floor tiling installation",
            "quantity": round(total_area, 2),
            "unit": "sqft",
            "rate": 22.0,
            "category": "labour"
        })
        
        # Update totals
        for item in self.labour:
            item["total"] = round(item["quantity"] * item["rate"], 2)
        
        return self.labour
    
    def calculate_equipment(self) -> List[Dict[str, Any]]:
        """Calculate equipment costs"""
        self.equipment = []
        
        total_area = self.cad_analysis.get("total_area", 0)
        
        # Scaffolding
        self.equipment.append({
            "item_name": "Scaffolding",
            "description": "Temporary support structure",
            "quantity": round(total_area * 0.5, 2),
            "unit": "sqft",
            "rate": 8.0,
            "category": "equipment"
        })
        
        # Machinery rental
        self.equipment.append({
            "item_name": "Machinery Rental",
            "description": "Concrete mixer and other tools",
            "quantity": 1,
            "unit": "lumpsum",
            "rate": 15000.0,
            "category": "equipment"
        })
        
        # Update totals
        for item in self.equipment:
            item["total"] = round(item["quantity"] * item["rate"], 2)
        
        return self.equipment
    
    def get_all_items(self) -> List[Dict[str, Any]]:
        """Get all BOQ items"""
        if not self.materials:
            self.calculate_materials()
        if not self.labour:
            self.calculate_labour()
        if not self.equipment:
            self.calculate_equipment()
        
        return self.materials + self.labour + self.equipment
    
    def get_totals(self) -> Dict[str, float]:
        """Get cost totals"""
        items = self.get_all_items()
        
        material_total = sum(i["total"] for i in self.materials)
        labour_total = sum(i["total"] for i in self.labour)
        equipment_total = sum(i["total"] for i in self.equipment)
        
        return {
            "total_material_cost": round(material_total, 2),
            "total_labour_cost": round(labour_total, 2),
            "total_equipment_cost": round(equipment_total, 2),
            "grand_total": round(material_total + labour_total + equipment_total, 2)
        }
    
    def export_to_dataframe(self) -> pd.DataFrame:
        """Export BOQ to pandas DataFrame"""
        items = self.get_all_items()
        df = pd.DataFrame(items)
        return df

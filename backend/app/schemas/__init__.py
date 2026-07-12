from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


# User schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    password: Optional[str] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


# Project schemas
class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class ProjectResponse(ProjectBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# CAD File schemas
class CADFileBase(BaseModel):
    filename: str


class CADFileUpload(CADFileBase):
    pass


class CADFileResponse(CADFileBase):
    id: int
    project_id: int
    file_path: str
    file_size: Optional[int] = None
    layers: Optional[str] = None
    entity_count: int
    wall_count: int
    room_count: int
    analysis_status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class CADAnalysisResponse(BaseModel):
    layers: list[str]
    entities: list[dict]
    wall_count: int
    room_count: int
    total_area: float
    total_perimeter: float


# BOQ schemas
class BOQItemBase(BaseModel):
    item_name: str
    description: Optional[str] = None
    quantity: float
    unit: str
    rate: float = 0.0
    category: Optional[str] = None


class BOQItemCreate(BOQItemBase):
    pass


class BOQItemResponse(BOQItemBase):
    id: int
    boq_id: int
    total: float
    
    class Config:
        from_attributes = True


class BOQBase(BaseModel):
    pass


class BOQCreate(BOQBase):
    cad_file_id: int


class BOQResponse(BOQBase):
    id: int
    project_id: int
    cad_file_id: int
    total_material_cost: float
    total_labour_cost: float
    total_equipment_cost: float
    grand_total: float
    created_at: datetime
    items: list[BOQItemResponse] = []
    
    class Config:
        from_attributes = True


class BOQExportRequest(BaseModel):
    format: str  # pdf, excel, csv

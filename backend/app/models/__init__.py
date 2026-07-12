from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    projects = relationship("Project", back_populates="owner")


class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    owner = relationship("User", back_populates="projects")
    cad_files = relationship("CADFile", back_populates="project")
    boqs = relationship("BOQ", back_populates="project")


class CADFile(Base):
    __tablename__ = "cad_files"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer)
    layers = Column(Text)  # JSON string of layer names
    entity_count = Column(Integer, default=0)
    wall_count = Column(Integer, default=0)
    room_count = Column(Integer, default=0)
    analysis_status = Column(String, default="pending")  # pending, processing, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    
    project = relationship("Project", back_populates="cad_files")
    boq = relationship("BOQ", back_populates="cad_file", uselist=False)


class BOQ(Base):
    __tablename__ = "boqs"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    cad_file_id = Column(Integer, ForeignKey("cad_files.id"), nullable=False)
    total_material_cost = Column(Float, default=0.0)
    total_labour_cost = Column(Float, default=0.0)
    total_equipment_cost = Column(Float, default=0.0)
    grand_total = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    project = relationship("Project", back_populates="boqs")
    cad_file = relationship("CADFile", back_populates="boq")
    items = relationship("BOQItem", back_populates="boq", cascade="all, delete-orphan")


class BOQItem(Base):
    __tablename__ = "boq_items"
    
    id = Column(Integer, primary_key=True, index=True)
    boq_id = Column(Integer, ForeignKey("boqs.id"), nullable=False)
    item_name = Column(String, nullable=False)
    description = Column(Text)
    quantity = Column(Float, nullable=False)
    unit = Column(String, nullable=False)
    rate = Column(Float, default=0.0)
    total = Column(Float, default=0.0)
    category = Column(String)  # material, labour, equipment
    
    boq = relationship("BOQ", back_populates="items")

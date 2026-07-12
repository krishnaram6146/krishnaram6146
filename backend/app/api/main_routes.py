from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import uuid
import json
from app.core.database import get_db
from app.core.config import get_settings
from app.models import User, Project, CADFile, BOQ, BOQItem
from app.schemas import (
    ProjectCreate, ProjectResponse, ProjectUpdate,
    CADFileResponse, CADAnalysisResponse,
    BOQResponse, BOQItemResponse
)
from app.api.auth import get_current_user
from app.cad import CADEngine
from app.services import QuantityCalculator, BOQGenerator

router = APIRouter()


@router.get("/projects", response_model=List[ProjectResponse])
def list_projects(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all projects for current user"""
    projects = db.query(Project).filter(
        Project.owner_id == current_user.id
    ).offset(skip).limit(limit).all()
    return projects


@router.post("/projects", response_model=ProjectResponse)
def create_project(
    project_data: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new project"""
    db_project = Project(
        name=project_data.name,
        description=project_data.description,
        owner_id=current_user.id
    )
    
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    
    return db_project


@router.get("/projects/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get project by ID"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.owner_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return project


@router.put("/projects/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    project_update: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update project"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.owner_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    update_data = project_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(project, field, value)
    
    db.commit()
    db.refresh(project)
    
    return project


@router.delete("/projects/{project_id}")
def delete_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete project"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.owner_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db.delete(project)
    db.commit()
    
    return {"message": "Project deleted successfully"}


# CAD File endpoints
@router.post("/projects/{project_id}/upload", response_model=CADFileResponse)
def upload_cad_file(
    project_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload CAD file for analysis"""
    # Verify project exists and belongs to user
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.owner_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Validate file type
    allowed_extensions = [".dxf", ".dwg"]
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Create upload directory
    settings = get_settings()
    upload_dir = os.path.join(settings.UPLOAD_DIR, str(project_id))
    os.makedirs(upload_dir, exist_ok=True)
    
    # Save file
    unique_filename = f"{uuid.uuid4()}_{file.filename}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    with open(file_path, "wb") as buffer:
        content = file.file.read()
        buffer.write(content)
    
    # Get file size
    file_size = len(content)
    
    # Create CAD file record
    db_cad_file = CADFile(
        project_id=project_id,
        filename=file.filename,
        file_path=file_path,
        file_size=file_size,
        analysis_status="pending"
    )
    
    db.add(db_cad_file)
    db.commit()
    db.refresh(db_cad_file)
    
    return db_cad_file


@router.post("/cad-files/{cad_file_id}/analyze", response_model=CADAnalysisResponse)
def analyze_cad_file(
    cad_file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze uploaded CAD file"""
    cad_file = db.query(CADFile).join(Project).filter(
        CADFile.id == cad_file_id,
        Project.owner_id == current_user.id
    ).first()
    
    if not cad_file:
        raise HTTPException(status_code=404, detail="CAD file not found")
    
    # Update status
    cad_file.analysis_status = "processing"
    db.commit()
    
    try:
        # Process CAD file
        engine = CADEngine(cad_file.file_path)
        result = engine.process()
        
        # Update CAD file with analysis results
        cad_file.layers = json.dumps(result["layers"])
        cad_file.entity_count = result["entity_count"]
        cad_file.wall_count = result["wall_count"]
        cad_file.room_count = result["room_count"]
        cad_file.analysis_status = "completed"
        
        db.commit()
        
        return CADAnalysisResponse(
            layers=result["layers"],
            entities=[{"type": e["type"], "layer": e["layer"]} for e in result["entities"][:50]],  # Limit entities
            wall_count=result["wall_count"],
            room_count=result["room_count"],
            total_area=result["total_area"],
            total_perimeter=result["total_perimeter"]
        )
        
    except Exception as e:
        cad_file.analysis_status = "failed"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/cad-files/{cad_file_id}", response_model=CADFileResponse)
def get_cad_file(
    cad_file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get CAD file details"""
    cad_file = db.query(CADFile).join(Project).filter(
        CADFile.id == cad_file_id,
        Project.owner_id == current_user.id
    ).first()
    
    if not cad_file:
        raise HTTPException(status_code=404, detail="CAD file not found")
    
    return cad_file


# BOQ endpoints
@router.post("/boq/generate", response_model=BOQResponse)
def generate_boq(
    cad_file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate BOQ from analyzed CAD file"""
    cad_file = db.query(CADFile).join(Project).filter(
        CADFile.id == cad_file_id,
        Project.owner_id == current_user.id
    ).first()
    
    if not cad_file:
        raise HTTPException(status_code=404, detail="CAD file not found")
    
    if cad_file.analysis_status != "completed":
        raise HTTPException(status_code=400, detail="CAD file must be analyzed first")
    
    # Check if BOQ already exists
    existing_boq = db.query(BOQ).filter(BOQ.cad_file_id == cad_file_id).first()
    if existing_boq:
        return existing_boq
    
    # Load CAD analysis data
    engine = CADEngine(cad_file.file_path)
    analysis = engine.process()
    
    # Calculate quantities
    calculator = QuantityCalculator(analysis)
    items = calculator.get_all_items()
    totals = calculator.get_totals()
    
    # Create BOQ
    db_boq = BOQ(
        project_id=cad_file.project_id,
        cad_file_id=cad_file_id,
        **totals
    )
    
    db.add(db_boq)
    db.commit()
    db.refresh(db_boq)
    
    # Create BOQ items
    for item_data in items:
        db_item = BOQItem(
            boq_id=db_boq.id,
            **item_data
        )
        db.add(db_item)
    
    db.commit()
    db.refresh(db_boq)
    
    return db_boq


@router.get("/boq/{boq_id}", response_model=BOQResponse)
def get_boq(
    boq_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get BOQ by ID"""
    boq = db.query(BOQ).join(Project).filter(
        BOQ.id == boq_id,
        Project.owner_id == current_user.id
    ).first()
    
    if not boq:
        raise HTTPException(status_code=404, detail="BOQ not found")
    
    return boq


@router.get("/boq/{boq_id}/export/{format}")
def export_boq(
    boq_id: int,
    format: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export BOQ in various formats"""
    boq = db.query(BOQ).join(Project).filter(
        BOQ.id == boq_id,
        Project.owner_id == current_user.id
    ).first()
    
    if not boq:
        raise HTTPException(status_code=404, detail="BOQ not found")
    
    # Get BOQ items
    items = db.query(BOQItem).filter(BOQItem.boq_id == boq_id).all()
    items_data = [
        {
            "item_name": item.item_name,
            "description": item.description,
            "quantity": item.quantity,
            "unit": item.unit,
            "rate": item.rate,
            "total": item.total,
            "category": item.category
        }
        for item in items
    ]
    
    totals = {
        "total_material_cost": boq.total_material_cost,
        "total_labour_cost": boq.total_labour_cost,
        "total_equipment_cost": boq.total_equipment_cost,
        "grand_total": boq.grand_total
    }
    
    project = db.query(Project).filter(Project.id == boq.project_id).first()
    project_info = {"name": project.name} if project else {}
    
    generator = BOQGenerator(items_data, totals, project_info)
    
    if format.lower() == "csv":
        from fastapi.responses import PlainTextResponse
        content = generator.to_csv()
        return PlainTextResponse(
            content=content,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=boq_{boq_id}.csv"}
        )
    
    elif format.lower() == "excel":
        from fastapi.responses import Response
        content = generator.to_excel()
        return Response(
            content=content,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename=boq_{boq_id}.xlsx"}
        )
    
    elif format.lower() == "pdf":
        from fastapi.responses import Response
        content = generator.to_pdf()
        return Response(
            content=content,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=boq_{boq_id}.pdf"}
        )
    
    else:
        raise HTTPException(status_code=400, detail="Invalid format. Use: csv, excel, pdf")

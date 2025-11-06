from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas import (
    ProjectCreate, ProjectResponse,
    UseCaseCreate, UseCaseResponse,
    ArtifactResponse, GenerateRequest, GenerateResponse
)
from app.models import Project, UseCase, Artifact
from services.ai_service import AIService

router = APIRouter()
ai_service = AIService()

@router.post("/projects", response_model=ProjectResponse)
async def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """Create a new project"""
    db_project = Project(**project.dict())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@router.get("/projects", response_model=List[ProjectResponse])
async def list_projects(db: Session = Depends(get_db)):
    """List all projects"""
    return db.query(Project).all()

@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: int, db: Session = Depends(get_db)):
    """Get project by ID"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.post("/projects/{project_id}/use-cases", response_model=UseCaseResponse)
async def create_use_case(
    project_id: int,
    use_case: UseCaseCreate,
    db: Session = Depends(get_db)
):
    """Create a use case for a project"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    db_use_case = UseCase(**use_case.dict(), project_id=project_id)
    db.add(db_use_case)
    db.commit()
    db.refresh(db_use_case)
    return db_use_case

@router.get("/projects/{project_id}/use-cases", response_model=List[UseCaseResponse])
async def list_use_cases(project_id: int, db: Session = Depends(get_db)):
    """List all use cases for a project"""
    return db.query(UseCase).filter(UseCase.project_id == project_id).all()

@router.get("/projects/{project_id}/artifacts", response_model=List[ArtifactResponse])
async def list_artifacts(project_id: int, db: Session = Depends(get_db)):
    """List all artifacts for a project"""
    return db.query(Artifact).filter(Artifact.project_id == project_id).all()

@router.post("/generate", response_model=GenerateResponse)
async def generate_artifacts(request: GenerateRequest, db: Session = Depends(get_db)):
    """Generate all artifacts from use cases"""
    project = db.query(Project).filter(Project.id == request.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    use_cases = [uc.dict() for uc in request.use_cases]
    generated_artifacts = []
    artifact_contents = {}

    # Generate artifacts based on requested types
    from app.models import ArtifactType

    if ArtifactType.WORKFLOW in request.artifact_types:
        workflow = await ai_service.generate_workflow(use_cases)
        artifact = Artifact(
            project_id=request.project_id,
            artifact_type=ArtifactType.WORKFLOW,
            title="System Workflow",
            content=workflow
        )
        db.add(artifact)
        artifact_contents['workflow'] = workflow

    if ArtifactType.PRD in request.artifact_types:
        prd = await ai_service.generate_prd(use_cases)
        artifact = Artifact(
            project_id=request.project_id,
            artifact_type=ArtifactType.PRD,
            title="Product Requirements Document",
            content=prd
        )
        db.add(artifact)
        artifact_contents['prd'] = prd

    if ArtifactType.CODE in request.artifact_types:
        code = await ai_service.generate_code(
            use_cases,
            artifact_contents.get('prd', '')
        )
        artifact = Artifact(
            project_id=request.project_id,
            artifact_type=ArtifactType.CODE,
            title="Implementation Code",
            content=code
        )
        db.add(artifact)
        artifact_contents['code'] = code

    if ArtifactType.TEST in request.artifact_types:
        tests = await ai_service.generate_tests(
            use_cases,
            artifact_contents.get('code', '')
        )
        artifact = Artifact(
            project_id=request.project_id,
            artifact_type=ArtifactType.TEST,
            title="Test Cases",
            content=tests
        )
        db.add(artifact)
        artifact_contents['tests'] = tests

    if ArtifactType.TRACEABILITY in request.artifact_types:
        traceability = await ai_service.generate_traceability_matrix(
            use_cases,
            artifact_contents
        )
        artifact = Artifact(
            project_id=request.project_id,
            artifact_type=ArtifactType.TRACEABILITY,
            title="Traceability Matrix",
            content=traceability
        )
        db.add(artifact)

    db.commit()

    artifacts = db.query(Artifact).filter(
        Artifact.project_id == request.project_id
    ).all()

    return GenerateResponse(
        project_id=request.project_id,
        artifacts=artifacts
    )

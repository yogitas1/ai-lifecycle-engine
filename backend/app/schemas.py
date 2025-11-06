from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models import ArtifactType

class UseCaseCreate(BaseModel):
    use_case_number: int
    title: str
    description: str

class UseCaseResponse(BaseModel):
    id: int
    project_id: int
    use_case_number: int
    title: str
    description: str
    created_at: datetime

    class Config:
        from_attributes = True

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None

class ProjectResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class ArtifactCreate(BaseModel):
    use_case_id: Optional[int] = None
    artifact_type: ArtifactType
    title: str
    content: str
    metadata: Optional[str] = None

class ArtifactResponse(BaseModel):
    id: int
    project_id: int
    use_case_id: Optional[int]
    artifact_type: ArtifactType
    title: str
    content: str
    metadata: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class GenerateRequest(BaseModel):
    project_id: int
    use_cases: List[UseCaseCreate]
    artifact_types: List[ArtifactType] = Field(
        default=[ArtifactType.WORKFLOW, ArtifactType.PRD, ArtifactType.CODE, ArtifactType.TEST, ArtifactType.TRACEABILITY]
    )

class GenerateResponse(BaseModel):
    project_id: int
    artifacts: List[ArtifactResponse]

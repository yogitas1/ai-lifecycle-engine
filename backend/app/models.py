from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum

class ArtifactType(str, enum.Enum):
    WORKFLOW = "workflow"
    PRD = "prd"
    CODE = "code"
    TEST = "test"
    TRACEABILITY = "traceability"

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    use_cases = relationship("UseCase", back_populates="project")
    artifacts = relationship("Artifact", back_populates="project")

class UseCase(Base):
    __tablename__ = "use_cases"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    use_case_number = Column(Integer, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", back_populates="use_cases")
    artifacts = relationship("Artifact", back_populates="use_case")

class Artifact(Base):
    __tablename__ = "artifacts"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    use_case_id = Column(Integer, ForeignKey("use_cases.id"), nullable=True)
    artifact_type = Column(Enum(ArtifactType), nullable=False)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    metadata = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    project = relationship("Project", back_populates="artifacts")
    use_case = relationship("UseCase", back_populates="artifacts")

"""Core Pydantic data models for the Track A Auto Ontology pipeline."""

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class SourceType(str, Enum):
    IRIS = "iris"
    DERIVED = "derived"
    REFERENCE = "reference"
    MINED = "mined"
    MANUAL = "manual"


class DecisionStatus(str, Enum):
    APPROVED = "approved"
    REJECTED = "rejected"
    PENDING_REVIEW = "pending_review"
    UNRESOLVED = "unresolved"


class ColumnMeta(BaseModel):
    name: str
    dtype: str = "string"
    is_pk: bool = False
    is_unique: bool = False
    nullable: bool = True
    description: str = ""


class TableMeta(BaseModel):
    table_name: str
    columns: list[ColumnMeta] = Field(default_factory=list)
    pk_column: str | None = None
    row_count: int | None = None


class MetadataSnapshot(BaseModel):
    source_mode: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    tables: dict[str, TableMeta] = Field(default_factory=dict)


class RelationshipCandidate(BaseModel):
    candidate_id: str
    from_table: str
    from_column: str
    to_table: str
    to_column: str
    rel_type: str
    from_label: str = ""
    to_label: str = ""
    confidence: float = 0.0
    method: str  # dr_rule | parref_rule | known_mapping | llm | agent
    evidence: dict[str, Any] = Field(default_factory=dict)


class RelationshipDecision(BaseModel):
    candidate_id: str
    from_label: str
    rel_type: str
    to_label: str
    status: DecisionStatus = DecisionStatus.PENDING_REVIEW
    confidence: float = 0.0
    provenance: str = ""
    evidence: dict[str, Any] = Field(default_factory=dict)


class ValidationResult(BaseModel):
    candidate_id: str
    pk_unique: bool = True
    fk_orphan_rate: float = 0.0
    duplicate_count: int = 0
    passed: bool = True
    notes: list[str] = Field(default_factory=list)


class RunManifest(BaseModel):
    run_id: str
    graph_version: str
    started_at: datetime = Field(default_factory=datetime.utcnow)
    source_mode: str
    stages_completed: list[str] = Field(default_factory=list)

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class OrganizationCreate(BaseModel):
    name: str
    address: Optional[str] = None
    cnpj: Optional[str] = None
    ein: Optional[str] = None


class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    cnpj: Optional[str] = None
    ein: Optional[str] = None


class OrganizationResponse(BaseModel):
    id: UUID
    name: str
    address: Optional[str] = None
    cnpj: Optional[str] = None
    ein: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class OrganizationDetail(OrganizationResponse):
    statistics: Dict[str, Any]


class OrganizationFilter(BaseModel):
    page: int = 1
    page_size: int = 100


class OrganizationList(BaseModel):
    organizations: List[OrganizationResponse]
    total_count: int
    page: int
    page_size: int
    total_pages: int

class ExamCreate(BaseModel):
    organization_name: str
    exam_type: Optional[str] = None
    patient_id: Optional[UUID] = None
    status: str = "pending"
    requested_at: Optional[datetime] = None
    notes: Optional[str] = None


class ExamUpdate(BaseModel):
    exam_type: Optional[str] = None
    patient_id: Optional[UUID] = None
    status: Optional[str] = None
    requested_at: Optional[datetime] = None
    notes: Optional[str] = None


class ExamResponse(BaseModel):
    id: UUID
    organization_id: UUID
    organization_name: Optional[str] = None
    patient_id: Optional[UUID] = None
    exam_type: Optional[str] = None
    status: str
    requested_at: Optional[datetime] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)



class MedicalExamRequestCreate(BaseModel):
    exam_type: str
    status: Optional[str] = "pending"
    patient_id: Optional[UUID] = None
    requesting_doctor_id: Optional[UUID] = None
    notes: Optional[str] = None
    requested_at: Optional[datetime] = None
    scheduled_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class MedicalExamRequestUpdate(BaseModel):
    exam_type: Optional[str] = None
    status: Optional[str] = None
    patient_id: Optional[UUID] = None
    requesting_doctor_id: Optional[UUID] = None
    notes: Optional[str] = None
    requested_at: Optional[datetime] = None
    scheduled_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class MedicalExamRequestFilters(BaseModel):
    status: Optional[str] = None
    patient_id: Optional[UUID] = None
    exam_type: Optional[str] = None
    page: Optional[int] = None
    page_size: Optional[int] = None

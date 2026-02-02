
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

from app.database import db
from app.schemas import (
    MedicalExamRequestCreate,
    MedicalExamRequestFilters,
    MedicalExamRequestUpdate,
)

VALID_STATUSES = frozenset(
    {"pending", "scheduled", "in_progress", "completed", "cancelled"}
)


class MedicalExamRequestProcessor:
    

    def __init__(self, database=None):
        self._db = database or db

    def create(
        self, organization_id: UUID, payload: MedicalExamRequestCreate
    ) -> Optional[Dict[str, Any]]:
        
        if not organization_id:
            raise ValueError("organization_id is required")
        if not payload.exam_type or not str(payload.exam_type).strip():
            raise ValueError("exam_type is required")
        if payload.status and payload.status not in VALID_STATUSES:
            raise ValueError(f"status must be one of: {sorted(VALID_STATUSES)}")

        request_data: Dict[str, Any] = {
            "exam_type": payload.exam_type.strip(),
            "status": payload.status or "pending",
            "patient_id": payload.patient_id,
            "requesting_doctor_id": payload.requesting_doctor_id,
            "notes": payload.notes,
            "requested_at": payload.requested_at,
            "scheduled_at": payload.scheduled_at,
            "completed_at": payload.completed_at,
        }
        return self._db.create_medical_exam_request(
            organization_id, request_data
        )

    def get_by_id(
        self, organization_id: UUID, request_id: UUID
    ) -> Optional[Dict[str, Any]]:
        
        if not organization_id:
            raise ValueError("organization_id is required")
        return self._db.get_medical_exam_request_by_id(
            organization_id, request_id
        )

    def list_by_organization(
        self,
        organization_id: UUID,
        filters: Optional[MedicalExamRequestFilters] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        
        if not organization_id:
            raise ValueError("organization_id is required")
        filter_dict: Optional[Dict[str, Any]] = None
        if filters:
            filter_dict = filters.model_dump(exclude_none=True)
        return self._db.get_medical_exam_requests_by_organization(
            organization_id, filter_dict
        )

    def update(
        self,
        organization_id: UUID,
        request_id: UUID,
        payload: MedicalExamRequestUpdate,
    ) -> Optional[Dict[str, Any]]:
        
        if not organization_id:
            raise ValueError("organization_id is required")
        update_dict = payload.model_dump(exclude_none=True)
        if "status" in update_dict and update_dict["status"] not in VALID_STATUSES:
            raise ValueError(f"status must be one of: {sorted(VALID_STATUSES)}")
        return self._db.update_medical_exam_request(
            organization_id, request_id, update_dict
        )

    def cancel(
        self, organization_id: UUID, request_id: UUID
    ) -> Optional[Dict[str, Any]]:
        
        if not organization_id:
            raise ValueError("organization_id is required")
        return self._db.cancel_medical_exam_request(
            organization_id, request_id
        )

    def complete(
        self, organization_id: UUID, request_id: UUID
    ) -> Optional[Dict[str, Any]]:
        
        if not organization_id:
            raise ValueError("organization_id is required")
        return self._db.complete_medical_exam_request(
            organization_id, request_id
        )



medical_exam_request_processor = MedicalExamRequestProcessor()

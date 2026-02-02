import logging
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from app.database import db

logger = logging.getLogger(__name__)


class ExamService:
    
    class ExamCreateDTO:
        def __init__(
            self,
            organization_name: str,  # Receives name, converts to ID
            exam_type: Optional[str] = None,
            patient_id: Optional[UUID] = None,
            status: str = "pending",
            requested_at: Optional[datetime] = None,
            notes: Optional[str] = None,
        ):
            self.organization_name = organization_name
            self.exam_type = exam_type
            self.patient_id = patient_id
            self.status = status
            self.requested_at = requested_at
            self.notes = notes

    class ExamUpdateDTO:
        def __init__(
            self,
            exam_type: Optional[str] = None,
            patient_id: Optional[UUID] = None,
            status: Optional[str] = None,
            requested_at: Optional[datetime] = None,
            notes: Optional[str] = None,
        ):
            self.exam_type = exam_type
            self.patient_id = patient_id
            self.status = status
            self.requested_at = requested_at
            self.notes = notes

    class ExamResponseDTO:
        def __init__(
            self,
            id: UUID,
            organization_id: UUID,
            organization_name: str,  # Added: returns organization name
            patient_id: Optional[UUID],
            exam_type: Optional[str],
            status: str,
            requested_at: Optional[datetime],
            notes: Optional[str],
            created_at: Optional[datetime],
            updated_at: Optional[datetime],
            deleted_at: Optional[datetime] = None,
        ):
            self.id = id
            self.organization_id = organization_id
            self.organization_name = organization_name
            self.patient_id = patient_id
            self.exam_type = exam_type
            self.status = status
            self.requested_at = requested_at
            self.notes = notes
            self.created_at = created_at
            self.updated_at = updated_at
            self.deleted_at = deleted_at

    def __init__(self):
        pass

    def _get_organization_id_by_name(self, organization_name: str) -> UUID:
        
        if not organization_name or not organization_name.strip():
            raise ValueError("Organization name cannot be empty")
        
        try:
            with db.get_connection() as conn:
                with conn.cursor() as cursor:
                    query = """
                        SELECT id FROM public.organizations 
                        WHERE name = %s AND deleted_at IS NULL
                    """
                    cursor.execute(query, (organization_name.strip(),))
                    row = cursor.fetchone()
                    
                    if not row:
                        logger.error("Organization not found with name: %s", organization_name)
                        raise ValueError(f"Organization with name '{organization_name}' not found")
                    
                    return UUID(row["id"])
        except Exception as e:
            logger.error("Error fetching organization by name: %s", e)
            raise Exception(f"Database error fetching organization: {e!s}") from e

    def _get_organization_name_by_id(self, organization_id: UUID) -> str:
        
        try:
            with db.get_connection() as conn:
                with conn.cursor() as cursor:
                    query = """
                        SELECT name FROM public.organizations 
                        WHERE id = %s AND deleted_at IS NULL
                    """
                    cursor.execute(query, (str(organization_id),))
                    row = cursor.fetchone()
                    
                    if not row:
                        logger.error("Organization not found with id: %s", organization_id)
                        return "Unknown Organization"
                    
                    return row["name"]
        except Exception as e:
            logger.error("Error fetching organization name by id: %s", e)
            return "Error fetching name"

    def create(self, exam: "ExamService.ExamCreateDTO") -> "ExamService.ExamResponseDTO":
        
        logger.info("Creating medical exam for organization: %s", exam.organization_name)

        
        organization_id = self._get_organization_id_by_name(exam.organization_name)

        try:
            with db.get_connection() as conn:
                with conn.cursor() as cursor:
                    
                    insert_query = """
                        INSERT INTO public.medical_exams (
                            organization_id, patient_id, exam_type, status,
                            requested_at, notes
                        ) VALUES (
                            %s, %s, %s, %s, %s, %s
                        )
                        RETURNING *
                    """
                    
                    
                    requested_at = exam.requested_at
                    
                    cursor.execute(
                        insert_query,
                        (
                            str(organization_id),
                            str(exam.patient_id) if exam.patient_id else None,
                            exam.exam_type,
                            exam.status or "pending",
                            requested_at,
                            exam.notes,
                        ),
                    )
                    row = cursor.fetchone()
                    conn.commit()
                    
                    if not row:
                        raise Exception("Failed to create medical exam")
                    
                    logger.info("Medical exam created with id: %s", row["id"])
                    
                    
                    row["organization_name"] = exam.organization_name
                    return self._map_to_response_dto(row)
                    
        except Exception as e:
            logger.error("Error creating medical exam: %s", e)
            raise Exception(f"Database error creating medical exam: {e!s}") from e

    def get_by_id(self, exam_id: UUID, organization_id: UUID) -> "ExamService.ExamResponseDTO":
        
        logger.info("Fetching medical exam by id: %s", exam_id)

        try:
            with db.get_connection() as conn:
                with conn.cursor() as cursor:
                    query = """
                        SELECT me.*, org.name as organization_name 
                        FROM public.medical_exams me
                        LEFT JOIN public.organizations org ON me.organization_id = org.id
                        WHERE me.id = %s 
                          AND me.organization_id = %s 
                          AND me.deleted_at IS NULL
                    """
                    cursor.execute(query, (str(exam_id), str(organization_id)))
                    row = cursor.fetchone()
                    
                    if not row:
                        raise Exception(f"Medical exam with id {exam_id} not found")
                    
                    return self._map_to_response_dto(row)
        except Exception as e:
            logger.error("Error fetching medical exam: %s", e)
            raise Exception(f"Database error fetching medical exam: {e!s}") from e

    def get_by_organization(
        self,
        organization_name: str,  # Receives name, not ID
        status: Optional[str] = None,
        include_deleted: bool = False,
    ) -> List["ExamService.ExamResponseDTO"]:
        
        logger.info("Fetching medical exams for organization: %s", organization_name)
        
        organization_id = self._get_organization_id_by_name(organization_name)

        try:
            with db.get_connection() as conn:
                with conn.cursor() as cursor:
                    base_query = """
                        SELECT me.*, org.name as organization_name 
                        FROM public.medical_exams me
                        LEFT JOIN public.organizations org ON me.organization_id = org.id
                        WHERE me.organization_id = %s
                    """
                    params = [str(organization_id)]
                    
                    if not include_deleted:
                        base_query += " AND me.deleted_at IS NULL"
                    
                    if status:
                        base_query += " AND me.status = %s"
                        params.append(status)
                    
                    base_query += " ORDER BY me.created_at DESC, me.requested_at DESC"
                    
                    cursor.execute(base_query, params)
                    rows = cursor.fetchall()
                    
                    return [self._map_to_response_dto(r) for r in rows]
        except Exception as e:
            logger.error("Error fetching medical exams by organization: %s", e)
            raise Exception(f"Database error fetching medical exams: {e!s}") from e

    def update(
        self,
        exam_id: UUID,
        organization_id: UUID,
        exam: "ExamService.ExamUpdateDTO",
    ) -> "ExamService.ExamResponseDTO":
        
        logger.info("Updating medical exam: %s", exam_id)

        try:
            with db.get_connection() as conn:
                with conn.cursor() as cursor:
                    
                    check_query = """
                        SELECT id FROM public.medical_exams
                        WHERE id = %s AND organization_id = %s AND deleted_at IS NULL
                    """
                    cursor.execute(check_query, (str(exam_id), str(organization_id)))
                    if not cursor.fetchone():
                        raise Exception(f"Medical exam with id {exam_id} not found")

                    
                    update_fields = []
                    params = []
                    
                    if exam.exam_type is not None:
                        update_fields.append("exam_type = %s")
                        params.append(exam.exam_type)
                    if exam.patient_id is not None:
                        update_fields.append("patient_id = %s")
                        params.append(str(exam.patient_id) if exam.patient_id else None)
                    if exam.status is not None:
                        update_fields.append("status = %s")
                        params.append(exam.status)
                    if exam.requested_at is not None:
                        update_fields.append("requested_at = %s")
                        params.append(exam.requested_at)
                    if exam.notes is not None:
                        update_fields.append("notes = %s")
                        params.append(exam.notes)

                    
                    if not update_fields:
                        return self.get_by_id(exam_id, organization_id)

                    
                    params.extend([str(exam_id), str(organization_id)])

                    update_query = f"""
                        UPDATE public.medical_exams
                        SET {", ".join(update_fields)}
                        WHERE id = %s AND organization_id = %s AND deleted_at IS NULL
                        RETURNING *
                    """
                    
                    cursor.execute(update_query, params)
                    row = cursor.fetchone()
                    conn.commit()
                    
                    if not row:
                        raise Exception(f"Medical exam with id {exam_id} not found")
                    
                    
                    row["organization_name"] = self._get_organization_name_by_id(organization_id)
                    return self._map_to_response_dto(row)
                    
        except Exception as e:
            logger.error("Error updating medical exam: %s", e)
            raise Exception(f"Database error updating medical exam: {e!s}") from e

    def delete(self, exam_id: UUID, organization_id: UUID) -> None:
        
        logger.info("Soft deleting medical exam: %s", exam_id)

        try:
            with db.get_connection() as conn:
                with conn.cursor() as cursor:
                    update_query = """
                        UPDATE public.medical_exams
                        SET deleted_at = NOW()
                        WHERE id = %s AND organization_id = %s AND deleted_at IS NULL
                        RETURNING id
                    """
                    cursor.execute(
                        update_query,
                        (str(exam_id), str(organization_id)),
                    )
                    conn.commit()
                    
                    if cursor.rowcount == 0:
                        raise Exception(f"Medical exam with id {exam_id} not found or already deleted")
                    
                    logger.info("Medical exam soft deleted: %s", exam_id)
        except Exception as e:
            logger.error("Error deleting medical exam: %s", e)
            raise Exception(f"Database error deleting medical exam: {e!s}") from e

    def restore(self, exam_id: UUID, organization_id: UUID) -> "ExamService.ExamResponseDTO":
        
        logger.info("Restoring medical exam: %s", exam_id)
        
        try:
            with db.get_connection() as conn:
                with conn.cursor() as cursor:
                    update_query = """
                        UPDATE public.medical_exams
                        SET deleted_at = NULL
                        WHERE id = %s AND organization_id = %s AND deleted_at IS NOT NULL
                        RETURNING *
                    """
                    cursor.execute(
                        update_query,
                        (str(exam_id), str(organization_id)),
                    )
                    row = cursor.fetchone()
                    conn.commit()
                    
                    if not row:
                        raise Exception(f"Medical exam with id {exam_id} not found or not deleted")
                    
                    
                    row["organization_name"] = self._get_organization_name_by_id(organization_id)
                    logger.info("Medical exam restored: %s", exam_id)
                    return self._map_to_response_dto(row)
        except Exception as e:
            logger.error("Error restoring medical exam: %s", e)
            raise Exception(f"Database error restoring medical exam: {e!s}") from e

    def get_organization_exams_summary(self, organization_name: str) -> dict:
        
        organization_id = self._get_organization_id_by_name(organization_name)
        
        try:
            with db.get_connection() as conn:
                with conn.cursor() as cursor:
                    query = """
                        SELECT 
                            COUNT(*) as total_exams,
                            COUNT(CASE WHEN deleted_at IS NOT NULL THEN 1 END) as deleted_exams,
                            COUNT(CASE WHEN deleted_at IS NULL THEN 1 END) as active_exams,
                            COUNT(CASE WHEN status = 'pending' AND deleted_at IS NULL THEN 1 END) as pending_exams,
                            COUNT(CASE WHEN status = 'completed' AND deleted_at IS NULL THEN 1 END) as completed_exams,
                            COUNT(CASE WHEN status = 'cancelled' AND deleted_at IS NULL THEN 1 END) as cancelled_exams,
                            MIN(created_at) as first_exam_date,
                            MAX(created_at) as last_exam_date
                        FROM public.medical_exams
                        WHERE organization_id = %s
                    """
                    cursor.execute(query, (str(organization_id),))
                    row = cursor.fetchone()
                    
                    return {
                        "organization_name": organization_name,
                        "organization_id": str(organization_id),
                        "total_exams": row["total_exams"] or 0,
                        "deleted_exams": row["deleted_exams"] or 0,
                        "active_exams": row["active_exams"] or 0,
                        "pending_exams": row["pending_exams"] or 0,
                        "completed_exams": row["completed_exams"] or 0,
                        "cancelled_exams": row["cancelled_exams"] or 0,
                        "first_exam_date": row["first_exam_date"],
                        "last_exam_date": row["last_exam_date"],
                    }
        except Exception as e:
            logger.error("Error fetching organization summary: %s", e)
            raise Exception(f"Database error fetching summary: {e!s}") from e

    def _map_to_response_dto(self, row) -> "ExamService.ExamResponseDTO":
        
        return self.ExamResponseDTO(
            id=UUID(row["id"]),
            organization_id=UUID(row["organization_id"]),
            organization_name=row.get("organization_name", "Unknown"),
            patient_id=UUID(row["patient_id"]) if row.get("patient_id") else None,
            exam_type=row.get("exam_type"),
            status=row.get("status") or "pending",
            requested_at=row.get("requested_at"),
            notes=row.get("notes"),
            created_at=row.get("created_at"),
            updated_at=row.get("updated_at"),
            deleted_at=row.get("deleted_at"),
        )



exam_service = ExamService()
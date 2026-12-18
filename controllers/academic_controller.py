"""Enrollment and grade workflows."""

from datetime import date
from typing import Any

from models.academic_model import AcademicModel


class AcademicController:
    STATUSES = {"enrolled", "completed", "withdrawn"}

    def __init__(self, model: AcademicModel | None = None) -> None:
        self.model = model or AcademicModel()

    def list(self, search: str = "") -> list[dict[str, Any]]:
        return self.model.list_enrollments(search)

    @staticmethod
    def _clean(raw: dict[str, Any]) -> dict[str, Any]:
        values = {key: str(raw.get(key, "")).strip() for key in (
            "student_id", "course_id", "academic_year", "semester", "enrolled_on", "status", "grade"
        )}
        for field in ("student_id", "course_id", "academic_year", "semester", "enrolled_on"):
            if not values[field]:
                raise ValueError(f"{field.replace('_', ' ').title()} is required.")
        try:
            values["student_id"] = int(values["student_id"])
            values["course_id"] = int(values["course_id"])
            values["enrolled_on"] = date.fromisoformat(values["enrolled_on"])
        except ValueError as error:
            raise ValueError("Student/course IDs must be whole numbers and date must be YYYY-MM-DD.") from error
        if values["student_id"] <= 0 or values["course_id"] <= 0:
            raise ValueError("Student and course IDs must be positive.")
        if values["status"] not in AcademicController.STATUSES:
            raise ValueError("Choose enrolled, completed, or withdrawn status.")
        values["grade"] = values["grade"] or None
        if values["grade"] and len(values["grade"]) > 10:
            raise ValueError("Grade cannot exceed 10 characters.")
        return values

    def create(self, raw: dict[str, Any]) -> int:
        return self.model.create_enrollment(self._clean(raw))

    def update(self, enrollment_id: int, raw: dict[str, Any]) -> int:
        return self.model.update_enrollment(enrollment_id, self._clean(raw))

    def delete(self, enrollment_id: int) -> int:
        return self.model.delete_enrollment(enrollment_id)

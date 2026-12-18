"""Student management workflows and validation."""

import re
from datetime import date
from typing import Any

from models.student_model import StudentModel


class StudentController:
    REQUIRED = ("student_code", "first_name", "last_name", "admission_date", "status")

    def __init__(self, model: StudentModel | None = None) -> None:
        self.model = model or StudentModel()

    def list(self, search: str = "") -> list[dict[str, Any]]:
        return self.model.list_students(search)

    @staticmethod
    def _date(value: str, label: str, optional: bool = False) -> date | None:
        value = value.strip()
        if not value and optional:
            return None
        try:
            return date.fromisoformat(value)
        except ValueError as error:
            raise ValueError(f"{label} must use YYYY-MM-DD format.") from error

    def _clean(self, raw: dict[str, Any]) -> dict[str, Any]:
        values = {key: str(raw.get(key, "")).strip() for key in StudentModel.FIELDS}
        for field in self.REQUIRED:
            if not values[field]:
                raise ValueError(f"{field.replace('_', ' ').title()} is required.")
        if values["status"] not in {"active", "inactive", "graduated", "suspended"}:
            raise ValueError("Choose a valid student status.")
        if values["gender"] and values["gender"] not in {"Female", "Male", "Other", "Prefer not to say"}:
            raise ValueError("Choose a valid gender.")
        if values["email"] and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", values["email"]):
            raise ValueError("Enter a valid email address.")
        values["date_of_birth"] = self._date(
            values["date_of_birth"], "Date of birth", optional=True
        )
        values["admission_date"] = self._date(values["admission_date"], "Admission date")
        for field in ("email", "phone", "gender", "address"):
            values[field] = values[field] or None
        return values

    def create(self, raw: dict[str, Any]) -> int:
        return self.model.create_student(self._clean(raw))

    def update(self, student_id: int, raw: dict[str, Any]) -> int:
        return self.model.update_student(student_id, self._clean(raw))

    def delete(self, student_id: int) -> int:
        return self.model.delete_student(student_id)
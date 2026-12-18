"""Course catalogue workflows and validation."""

from decimal import Decimal, InvalidOperation
from typing import Any

from models.course_model import CourseModel


class CourseController:
    def __init__(self, model: CourseModel | None = None) -> None:
        self.model = model or CourseModel()

    def list(self, search: str = "") -> list[dict[str, Any]]:
        return self.model.list_courses(search)

    @staticmethod
    def _clean(raw: dict[str, Any]) -> dict[str, Any]:
        values = {key: str(raw.get(key, "")).strip() for key in CourseModel.FIELDS}
        for field in ("course_code", "name", "department", "credits"):
            if not values[field]:
                raise ValueError(f"{field.replace('_', ' ').title()} is required.")
        try:
            values["credits"] = int(values["credits"])
            values["fee"] = Decimal(values["fee"] or "0")
        except (ValueError, InvalidOperation) as error:
            raise ValueError("Credits must be a whole number and fee must be numeric.") from error
        if not values["fee"].is_finite() or values["credits"] <= 0 or values["fee"] < 0:
            raise ValueError("Credits must be positive and fee cannot be negative.")
        if values["is_active"].lower() not in {"yes", "no", "true", "false", "1", "0"}:
            raise ValueError("Active must be Yes or No.")
        values["is_active"] = values["is_active"].lower() in {"yes", "true", "1"}
        values["description"] = values["description"] or None
        return values

    def create(self, raw: dict[str, Any]) -> int:
        return self.model.create_course(self._clean(raw))

    def update(self, course_id: int, raw: dict[str, Any]) -> int:
        return self.model.update_course(course_id, self._clean(raw))

    def delete(self, course_id: int) -> int:
        return self.model.delete_course(course_id)

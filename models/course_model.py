"""Course catalogue operations."""

from typing import Any

from models.base_model import BaseModel


class CourseModel(BaseModel):
    FIELDS = ("course_code", "name", "department", "credits", "fee", "description", "is_active")

    def list_courses(self, search: str = "") -> list[dict[str, Any]]:
        term = f"%{search.strip()}%"
        return self.fetch_all(
            "SELECT id, course_code, name, department, credits, fee, description, is_active "
            "FROM courses WHERE course_code LIKE %s OR name LIKE %s OR department LIKE %s "
            "ORDER BY name",
            (term, term, term),
        )

    def create_course(self, values: dict[str, Any]) -> int:
        columns = ", ".join(self.FIELDS)
        placeholders = ", ".join(["%s"] * len(self.FIELDS))
        return self.execute(
            f"INSERT INTO courses ({columns}) VALUES ({placeholders})",
            tuple(values[field] for field in self.FIELDS),
        )

    def update_course(self, course_id: int, values: dict[str, Any]) -> int:
        assignments = ", ".join(f"{field} = %s" for field in self.FIELDS)
        return self.execute(
            f"UPDATE courses SET {assignments} WHERE id = %s",
            tuple(values[field] for field in self.FIELDS) + (course_id,),
        )

    def delete_course(self, course_id: int) -> int:
        return self.execute("DELETE FROM courses WHERE id = %s", (course_id,))

    def count_courses(self) -> int:
        result = self.fetch_one("SELECT COUNT(*) AS total FROM courses WHERE is_active = 1")
        return int(result["total"]) if result else 0
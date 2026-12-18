"""Student records and search operations."""

from typing import Any

from models.base_model import BaseModel


class StudentModel(BaseModel):
    FIELDS = (
        "student_code",
        "first_name",
        "last_name",
        "email",
        "phone",
        "date_of_birth",
        "gender",
        "address",
        "admission_date",
        "status",
    )

    def list_students(self, search: str = "") -> list[dict[str, Any]]:
        term = f"%{search.strip()}%"
        return self.fetch_all(
            "SELECT id, student_code, first_name, last_name, email, phone, "
            "date_of_birth, gender, address, admission_date, status "
            "FROM students WHERE student_code LIKE %s OR first_name LIKE %s "
            "OR last_name LIKE %s OR email LIKE %s "
            "ORDER BY last_name, first_name",
            (term, term, term, term),
        )

    def get_student(self, student_id: int) -> dict[str, Any] | None:
        return self.fetch_one("SELECT * FROM students WHERE id = %s", (student_id,))

    def create_student(self, values: dict[str, Any]) -> int:
        columns = ", ".join(self.FIELDS)
        placeholders = ", ".join(["%s"] * len(self.FIELDS))
        return self.execute(
            f"INSERT INTO students ({columns}) VALUES ({placeholders})",
            tuple(values[field] for field in self.FIELDS),
        )

    def update_student(self, student_id: int, values: dict[str, Any]) -> int:
        assignments = ", ".join(f"{field} = %s" for field in self.FIELDS)
        return self.execute(
            f"UPDATE students SET {assignments} WHERE id = %s",
            tuple(values[field] for field in self.FIELDS) + (student_id,),
        )

    def delete_student(self, student_id: int) -> int:
        return self.execute("DELETE FROM students WHERE id = %s", (student_id,))

    def count_students(self) -> int:
        result = self.fetch_one("SELECT COUNT(*) AS total FROM students")
        return int(result["total"]) if result else 0
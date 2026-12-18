"""Student-course enrollment and academic progress operations."""

from typing import Any

from models.base_model import BaseModel


class AcademicModel(BaseModel):
    def list_enrollments(self, search: str = "") -> list[dict[str, Any]]:
        term = f"%{search.strip()}%"
        return self.fetch_all(
            "SELECT e.id, e.student_id, "
            "CONCAT(s.first_name, ' ', s.last_name) AS student_name, "
            "e.course_id, c.name AS course_name, e.academic_year, e.semester, "
            "e.enrolled_on, e.status, e.grade "
            "FROM enrollments e JOIN students s ON s.id = e.student_id "
            "JOIN courses c ON c.id = e.course_id "
            "WHERE s.student_code LIKE %s OR s.first_name LIKE %s "
            "OR s.last_name LIKE %s OR c.name LIKE %s OR e.academic_year LIKE %s "
            "ORDER BY e.academic_year DESC, student_name",
            (term, term, term, term, term),
        )

    def create_enrollment(self, values: dict[str, Any]) -> int:
        return self.execute(
            "INSERT INTO enrollments "
            "(student_id, course_id, academic_year, semester, enrolled_on, status, grade) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (
                values["student_id"],
                values["course_id"],
                values["academic_year"],
                values["semester"],
                values["enrolled_on"],
                values["status"],
                values["grade"],
            ),
        )

    def update_enrollment(self, enrollment_id: int, values: dict[str, Any]) -> int:
        return self.execute(
            "UPDATE enrollments SET student_id = %s, course_id = %s, academic_year = %s, "
            "semester = %s, enrolled_on = %s, status = %s, grade = %s WHERE id = %s",
            (
                values["student_id"],
                values["course_id"],
                values["academic_year"],
                values["semester"],
                values["enrolled_on"],
                values["status"],
                values["grade"],
                enrollment_id,
            ),
        )

    def delete_enrollment(self, enrollment_id: int) -> int:
        return self.execute("DELETE FROM enrollments WHERE id = %s", (enrollment_id,))

    def count_enrollments(self) -> int:
        result = self.fetch_one(
            "SELECT COUNT(*) AS total FROM enrollments WHERE status = 'enrolled'"
        )
        return int(result["total"]) if result else 0
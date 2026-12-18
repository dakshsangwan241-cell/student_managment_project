"""Dashboard summary queries."""

from decimal import Decimal

from controllers.academic_controller import AcademicController
from models.course_model import CourseModel
from models.fee_model import FeeModel
from models.student_model import StudentModel


class DashboardController:
    def __init__(self) -> None:
        self.students = StudentModel()
        self.courses = CourseModel()
        self.academics = AcademicController()
        self.fees = FeeModel()

    def summary(self) -> dict[str, int | Decimal]:
        return {
            "students": self.students.count_students(),
            "courses": self.courses.count_courses(),
            "enrollments": self.academics.model.count_enrollments(),
            "fees": self.fees.total_collected(),
        }

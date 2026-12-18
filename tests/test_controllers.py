import unittest
from datetime import date
from decimal import Decimal

from controllers.academic_controller import AcademicController
from controllers.course_controller import CourseController
from controllers.fee_controller import FeeController
from controllers.student_controller import StudentController
from models.auth_model import AuthModel


class CapturingModel:
    def __init__(self) -> None:
        self.values = None

    def create_student(self, values):
        self.values = values
        return 1

    def create_course(self, values):
        self.values = values
        return 1

    def create_enrollment(self, values):
        self.values = values
        return 1

    def record_payment(self, values):
        self.values = values
        return 1


class ControllerValidationTests(unittest.TestCase):
    def test_student_normalizes_optional_fields_and_dates(self) -> None:
        model = CapturingModel()
        controller = StudentController(model)
        controller.create(
            {
                "student_code": "S-001",
                "first_name": "Ada",
                "last_name": "Lovelace",
                "admission_date": "2026-09-01",
                "status": "active",
            }
        )
        self.assertEqual(model.values["admission_date"], date(2026, 9, 1))
        self.assertIsNone(model.values["email"])
        self.assertIsNone(model.values["date_of_birth"])

    def test_student_rejects_invalid_email(self) -> None:
        controller = StudentController(CapturingModel())
        with self.assertRaisesRegex(ValueError, "valid email"):
            controller.create(
                {
                    "student_code": "S-001",
                    "first_name": "Ada",
                    "last_name": "Lovelace",
                    "email": "not-an-email",
                    "admission_date": "2026-09-01",
                    "status": "active",
                }
            )

    def test_course_converts_numeric_and_boolean_values(self) -> None:
        model = CapturingModel()
        CourseController(model).create(
            {
                "course_code": "CS101",
                "name": "Programming",
                "department": "Computing",
                "credits": "4",
                "fee": "125.50",
                "is_active": "Yes",
            }
        )
        self.assertEqual(model.values["credits"], 4)
        self.assertEqual(model.values["fee"], Decimal("125.50"))
        self.assertTrue(model.values["is_active"])

    def test_payment_rejects_non_finite_amount(self) -> None:
        controller = FeeController(CapturingModel())
        with self.assertRaisesRegex(ValueError, "positive"):
            controller.record(
                {
                    "student_id": "1",
                    "amount": "NaN",
                    "paid_on": "2026-09-01",
                    "payment_method": "Cash",
                }
            )

    def test_enrollment_rejects_non_positive_student_id(self) -> None:
        controller = AcademicController(CapturingModel())
        with self.assertRaisesRegex(ValueError, "positive"):
            controller.create(
                {
                    "student_id": "0",
                    "course_id": "1",
                    "academic_year": "2026-2027",
                    "semester": "Semester 1",
                    "enrolled_on": "2026-09-01",
                    "status": "enrolled",
                }
            )


class PasswordHashTests(unittest.TestCase):
    def test_password_hash_is_salted_and_verified(self) -> None:
        first = AuthModel._hash_password("long-enough-password")
        second = AuthModel._hash_password("long-enough-password")
        self.assertNotEqual(first, second)
        self.assertTrue(AuthModel._verify_password("long-enough-password", first))
        self.assertFalse(AuthModel._verify_password("incorrect-password", first))


if __name__ == "__main__":
    unittest.main()

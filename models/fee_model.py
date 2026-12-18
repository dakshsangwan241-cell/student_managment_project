"""Fee payment recording and reporting."""

from decimal import Decimal
from typing import Any

from models.base_model import BaseModel


class FeeModel(BaseModel):
    def list_payments(self, search: str = "") -> list[dict[str, Any]]:
        term = f"%{search.strip()}%"
        return self.fetch_all(
            "SELECT p.id, p.student_id, s.student_code, "
            "CONCAT(s.first_name, ' ', s.last_name) AS student_name, "
            "p.amount, p.paid_on, p.payment_method, p.reference, p.notes "
            "FROM fee_payments p JOIN students s ON s.id = p.student_id "
            "WHERE s.student_code LIKE %s OR s.first_name LIKE %s "
            "OR s.last_name LIKE %s OR p.reference LIKE %s "
            "ORDER BY p.paid_on DESC, p.id DESC",
            (term, term, term, term),
        )

    def record_payment(self, values: dict[str, Any]) -> int:
        return self.execute(
            "INSERT INTO fee_payments "
            "(student_id, amount, paid_on, payment_method, reference, notes) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (
                values["student_id"],
                values["amount"],
                values["paid_on"],
                values["payment_method"],
                values["reference"],
                values["notes"],
            ),
        )

    def total_collected(self) -> Decimal:
        result = self.fetch_one("SELECT COALESCE(SUM(amount), 0) AS total FROM fee_payments")
        return Decimal(result["total"]) if result else Decimal("0.00")
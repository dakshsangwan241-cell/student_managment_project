"""Fee payment workflows and validation."""

from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

from models.fee_model import FeeModel


class FeeController:
    METHODS = {"Cash", "Card", "Bank transfer", "Online"}

    def __init__(self, model: FeeModel | None = None) -> None:
        self.model = model or FeeModel()

    def list(self, search: str = "") -> list[dict[str, Any]]:
        return self.model.list_payments(search)

    @staticmethod
    def _clean(raw: dict[str, Any]) -> dict[str, Any]:
        values = {key: str(raw.get(key, "")).strip() for key in (
            "student_id", "amount", "paid_on", "payment_method", "reference", "notes"
        )}
        for field in ("student_id", "amount", "paid_on", "payment_method"):
            if not values[field]:
                raise ValueError(f"{field.replace('_', ' ').title()} is required.")
        try:
            values["student_id"] = int(values["student_id"])
            values["amount"] = Decimal(values["amount"])
            values["paid_on"] = date.fromisoformat(values["paid_on"])
        except (ValueError, InvalidOperation) as error:
            raise ValueError("Student ID must be an integer, amount numeric, and date YYYY-MM-DD.") from error
        if (
            values["student_id"] <= 0
            or not values["amount"].is_finite()
            or values["amount"] <= 0
        ):
            raise ValueError("Student ID and payment amount must be positive.")
        if values["payment_method"] not in FeeController.METHODS:
            raise ValueError("Choose Cash, Card, Bank transfer, or Online.")
        values["reference"] = values["reference"] or None
        values["notes"] = values["notes"] or None
        return values

    def record(self, raw: dict[str, Any]) -> int:
        return self.model.record_payment(self._clean(raw))

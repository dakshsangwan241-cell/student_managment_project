"""Authentication workflows and input checks."""

from models.auth_model import AuthModel


class AuthController:
    def __init__(self, model: AuthModel | None = None) -> None:
        self.model = model or AuthModel()

    def login(self, username: str, password: str) -> dict | None:
        if not username.strip() or not password:
            raise ValueError("Enter both username and password.")
        return self.model.authenticate(username, password)

    def create_user(
        self, username: str, password: str, full_name: str, role: str = "staff"
    ) -> int:
        if len(username.strip()) < 3:
            raise ValueError("Username must contain at least 3 characters.")
        if len(password) < 10:
            raise ValueError("Password must contain at least 10 characters.")
        if not full_name.strip():
            raise ValueError("Full name is required.")
        if role not in {"admin", "staff"}:
            raise ValueError("Role must be admin or staff.")
        return self.model.create_user(username, password, full_name, role)
"""User authentication and account management."""

import hashlib
import hmac
import secrets

from models.base_model import BaseModel


class AuthModel(BaseModel):
    HASH_ITERATIONS = 310_000

    @classmethod
    def _hash_password(cls, password: str) -> str:
        salt = secrets.token_bytes(16)
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, cls.HASH_ITERATIONS
        )
        return "pbkdf2_sha256${}${}${}".format(
            cls.HASH_ITERATIONS,
            salt.hex(),
            digest.hex(),
        )

    @staticmethod
    def _verify_password(password: str, stored_hash: str) -> bool:
        try:
            algorithm, rounds, salt_hex, digest_hex = stored_hash.split("$")
            if algorithm != "pbkdf2_sha256":
                return False
            actual = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                bytes.fromhex(salt_hex),
                int(rounds),
            )
            return hmac.compare_digest(actual.hex(), digest_hex)
        except (ValueError, TypeError):
            return False

    def authenticate(self, username: str, password: str) -> dict | None:
        user = self.fetch_one(
            "SELECT id, username, password_hash, full_name, role, is_active "
            "FROM users WHERE username = %s",
            (username.strip(),),
        )
        if not user or not user["is_active"]:
            return None
        if not self._verify_password(password, user["password_hash"]):
            return None
        return {key: value for key, value in user.items() if key != "password_hash"}

    def create_user(
        self, username: str, password: str, full_name: str, role: str = "staff"
    ) -> int:
        password_hash = self._hash_password(password)
        return self.execute(
            "INSERT INTO users (username, password_hash, full_name, role) "
            "VALUES (%s, %s, %s, %s)",
            (username.strip(), password_hash, full_name.strip(), role),
        )
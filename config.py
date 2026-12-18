"""Application configuration loaded from environment variables."""

import os


class Config:
    DB_HOST = os.getenv("STUDENT_DB_HOST", "localhost")
    DB_PORT = int(os.getenv("STUDENT_DB_PORT", "3306"))
    DB_USER = os.getenv("STUDENT_DB_USER", "root")
    DB_PASSWORD_CONFIGURED = "STUDENT_DB_PASSWORD" in os.environ
    DB_PASSWORD = os.getenv("STUDENT_DB_PASSWORD", "")
    DB_NAME = os.getenv("STUDENT_DB_NAME", "student_management_app")
    DB_CONNECTION_TIMEOUT = int(os.getenv("STUDENT_DB_CONNECTION_TIMEOUT", "8"))
    APP_TITLE = "Student Management System"

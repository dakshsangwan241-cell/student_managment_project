"""Application entry point."""

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

import mysql.connector

from config import Config
from dashboard_view import DashboardView
from models.database import Database
from views.login_view import LoginView


def main() -> int:
    root = tk.Tk()
    root.title(Config.APP_TITLE)
    root.geometry("1180x720")
    root.minsize(900, 560)
    ttk.Style(root).theme_use("clam")

    if not Config.DB_PASSWORD_CONFIGURED:
        password = simpledialog.askstring(
            "MySQL connection",
            f"Enter the MySQL password for user '{Config.DB_USER}':",
            show="*",
            parent=root,
        )
        if password is None:
            root.destroy()
            return 1
        Config.DB_PASSWORD = password

    try:
        Database().test_connection()
    except mysql.connector.Error as error:
        messagebox.showerror(
            "Cannot connect to MySQL",
            f"{error}\n\nCheck the database settings in your environment and confirm "
            "that database/schema.sql has been applied.",
            parent=root,
        )
        root.destroy()
        return 1

    def show_login() -> None:
        login = LoginView(root, show_dashboard)
        login.pack(expand=True)

    def show_dashboard(user: dict) -> None:
        for child in root.winfo_children():
            child.destroy()
        dashboard = DashboardView(root, user, show_login)
        dashboard.pack(fill="both", expand=True)

    show_login()
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Tkinter sign-in screen."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

import mysql.connector

from controllers.auth_controller import AuthController


class LoginView(ttk.Frame):
    def __init__(
        self,
        master: tk.Misc,
        on_authenticated: Callable[[dict], None],
        controller: AuthController | None = None,
    ) -> None:
        super().__init__(master, padding=32)
        self.controller = controller or AuthController()
        self.on_authenticated = on_authenticated
        self.username = tk.StringVar()
        self.password = tk.StringVar()
        self._build()

    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        panel = ttk.Frame(self, padding=28, relief="groove")
        panel.grid(row=0, column=0, sticky="nsew")
        panel.columnconfigure(0, weight=1)

        ttk.Label(panel, text="Student Management", font=("Segoe UI", 22, "bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 4)
        )
        ttk.Label(panel, text="Sign in to manage campus records").grid(
            row=1, column=0, sticky="w", pady=(0, 22)
        )
        ttk.Label(panel, text="Username").grid(row=2, column=0, sticky="w")
        username_entry = ttk.Entry(panel, textvariable=self.username, width=34)
        username_entry.grid(row=3, column=0, sticky="ew", pady=(4, 14))
        ttk.Label(panel, text="Password").grid(row=4, column=0, sticky="w")
        self.password_entry = ttk.Entry(panel, textvariable=self.password, show="*", width=34)
        self.password_entry.grid(row=5, column=0, sticky="ew", pady=(4, 18))
        ttk.Button(panel, text="Sign in", command=self._submit).grid(
            row=6, column=0, sticky="ew"
        )
        username_entry.focus_set()
        self.password_entry.bind("<Return>", self._submit_on_enter)
        username_entry.bind("<Return>", self._focus_password)

    def _submit_on_enter(self, event: tk.Event) -> None:
        if event.widget is self.password_entry:
            self._submit()

    def _focus_password(self, event: tk.Event) -> None:
        if event.widget is not None:
            self.password_entry.focus_set()

    def _submit(self) -> None:
        try:
            user = self.controller.login(self.username.get(), self.password.get())
        except ValueError as error:
            messagebox.showwarning("Sign in", str(error), parent=self)
            return
        except mysql.connector.Error as error:
            messagebox.showerror("Database error", str(error), parent=self)
            return
        if user is None:
            messagebox.showerror("Sign in failed", "Incorrect username or password.", parent=self)
            self.password.set("")
            return
        self.on_authenticated(user)
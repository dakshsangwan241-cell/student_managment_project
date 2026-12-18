"""Main Tkinter dashboard and record-management tabs."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any

import mysql.connector

from controllers.academic_controller import AcademicController
from controllers.course_controller import CourseController
from controllers.dashboard_controller import DashboardController
from controllers.fee_controller import FeeController
from controllers.student_controller import StudentController


class RecordForm(tk.Toplevel):
    def __init__(
        self,
        master: tk.Misc,
        title: str,
        fields: list[tuple[str, str, str, tuple[str, ...]]],
        initial: dict[str, Any] | None,
        on_save: Any,
    ) -> None:
        super().__init__(master)
        self.title(title)
        self.transient(master.winfo_toplevel())
        self.grab_set()
        self.resizable(True, False)
        self.fields = fields
        self.on_save = on_save
        self.variables: dict[str, tk.StringVar] = {}
        self.columnconfigure(1, weight=1)

        for row, (label, key, kind, choices) in enumerate(fields):
            ttk.Label(self, text=label).grid(row=row, column=0, sticky="w", padx=12, pady=5)
            value = (initial or {}).get(key, "")
            if isinstance(value, bool):
                value = "Yes" if value else "No"
            elif value is None:
                value = ""
            variable = tk.StringVar(value=str(value))
            self.variables[key] = variable
            if kind == "choice":
                widget = ttk.Combobox(self, textvariable=variable, values=choices, state="readonly")
            else:
                widget = ttk.Entry(self, textvariable=variable, width=38)
            widget.grid(row=row, column=1, sticky="ew", padx=12, pady=5)

        actions = ttk.Frame(self)
        actions.grid(row=len(fields), column=0, columnspan=2, sticky="e", padx=12, pady=12)
        ttk.Button(actions, text="Cancel", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(actions, text="Save", command=self._save).pack(side="right")

    def _save(self) -> None:
        values = {key: variable.get() for key, variable in self.variables.items()}
        if self.on_save(values):
            self.destroy()


class RecordTab(ttk.Frame):
    def __init__(
        self,
        master: tk.Misc,
        title: str,
        controller: Any,
        columns: list[tuple[str, str, int]],
        fields: list[tuple[str, str, str, tuple[str, ...]]],
        can_edit: bool = True,
        can_delete: bool = True,
        add_label: str = "Add record",
    ) -> None:
        super().__init__(master, padding=12)
        self.controller = controller
        self.title = title
        self.columns = columns
        self.fields = fields
        self.can_edit = can_edit
        self.can_delete = can_delete
        self.add_label = add_label
        self.rows: dict[str, dict[str, Any]] = {}
        self.search = tk.StringVar()
        self._build()
        self.refresh()

    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        toolbar = ttk.Frame(self)
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        ttk.Label(toolbar, text=f"{self.title}", font=("Segoe UI", 14, "bold")).pack(side="left")
        ttk.Entry(toolbar, textvariable=self.search, width=26).pack(side="right", padx=(6, 0))
        ttk.Button(toolbar, text="Search", command=self.refresh).pack(side="right")
        ttk.Button(toolbar, text="Refresh", command=self.refresh).pack(side="right", padx=6)

        table_frame = ttk.Frame(self)
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        column_ids = [key for key, _, _ in self.columns]
        self.tree = ttk.Treeview(table_frame, columns=column_ids, show="headings", selectmode="browse")
        for key, heading, width in self.columns:
            self.tree.heading(key, text=heading)
            self.tree.column(key, width=width, minwidth=70, anchor="w")
        vertical = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        horizontal = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        self.tree.bind("<Double-1>", self._edit_on_double_click)

    def _edit_on_double_click(self, event: tk.Event) -> None:
        if event.widget is self.tree:
            self._edit()

        actions = ttk.Frame(self)
        actions.grid(row=2, column=0, sticky="e", pady=(10, 0))
        ttk.Button(actions, text=self.add_label, command=self._add).pack(side="left", padx=4)
        if self.can_edit:
            ttk.Button(actions, text="Edit selected", command=self._edit).pack(side="left", padx=4)
        if self.can_delete:
            ttk.Button(actions, text="Delete selected", command=self._delete).pack(side="left", padx=4)

    def _show_error(self, error: Exception) -> None:
        messagebox.showerror(f"{self.title} error", str(error), parent=self)

    def refresh(self) -> None:
        try:
            records = self.controller.list(self.search.get())
        except mysql.connector.Error as error:
            self._show_error(error)
            return
        self.rows.clear()
        self.tree.delete(*self.tree.get_children())
        for record in records:
            record_id = str(record["id"])
            self.rows[record_id] = record
            displayed = [self._display(record.get(key)) for key, _, _ in self.columns]
            self.tree.insert("", "end", iid=record_id, values=displayed)

    @staticmethod
    def _display(value: Any) -> str:
        if value is None:
            return ""
        if isinstance(value, bool):
            return "Yes" if value else "No"
        if hasattr(value, "isoformat"):
            return value.isoformat()
        return str(value)

    def _selected(self) -> tuple[str, dict[str, Any]] | None:
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Select a record", "Choose a record first.", parent=self)
            return None
        record_id = selection[0]
        return record_id, self.rows[record_id]

    def _add(self) -> None:
        self._open_form(None)

    def _edit(self) -> None:
        if not self.can_edit:
            return
        selected = self._selected()
        if selected:
            self._open_form(selected)

    def _open_form(self, selected: tuple[str, dict[str, Any]] | None) -> None:
        record_id, record = selected if selected else ("", {})

        def save(values: dict[str, Any]) -> bool:
            try:
                if record_id:
                    self.controller.update(int(record_id), values)
                elif hasattr(self.controller, "record"):
                    self.controller.record(values)
                else:
                    self.controller.create(values)
            except (ValueError, mysql.connector.Error) as error:
                self._show_error(error)
                return False
            self.refresh()
            return True

        RecordForm(
            self,
            f"{'Edit' if record_id else 'Add'} {self.title[:-1] if self.title.endswith('s') else self.title}",
            self.fields,
            record,
            save,
        )

    def _delete(self) -> None:
        if not self.can_delete:
            return
        selected = self._selected()
        if not selected:
            return
        record_id, _ = selected
        if not messagebox.askyesno(
            "Confirm deletion",
            "Delete this record? Related records may prevent deletion.",
            parent=self,
        ):
            return
        try:
            self.controller.delete(int(record_id))
        except mysql.connector.Error as error:
            self._show_error(error)
            return
        self.refresh()


class DashboardView(ttk.Frame):
    STUDENT_FIELDS = [
        ("Student code", "student_code", "text", ()),
        ("First name", "first_name", "text", ()),
        ("Last name", "last_name", "text", ()),
        ("Email", "email", "text", ()),
        ("Phone", "phone", "text", ()),
        ("Date of birth (YYYY-MM-DD)", "date_of_birth", "text", ()),
        ("Gender", "gender", "choice", ("", "Female", "Male", "Other", "Prefer not to say")),
        ("Address", "address", "text", ()),
        ("Admission date (YYYY-MM-DD)", "admission_date", "text", ()),
        ("Status", "status", "choice", ("active", "inactive", "graduated", "suspended")),
    ]
    COURSE_FIELDS = [
        ("Course code", "course_code", "text", ()),
        ("Name", "name", "text", ()),
        ("Department", "department", "text", ()),
        ("Credits", "credits", "text", ()),
        ("Fee", "fee", "text", ()),
        ("Description", "description", "text", ()),
        ("Active", "is_active", "choice", ("Yes", "No")),
    ]
    ENROLLMENT_FIELDS = [
        ("Student ID", "student_id", "text", ()),
        ("Course ID", "course_id", "text", ()),
        ("Academic year", "academic_year", "text", ()),
        ("Semester", "semester", "text", ()),
        ("Enrolled on (YYYY-MM-DD)", "enrolled_on", "text", ()),
        ("Status", "status", "choice", ("enrolled", "completed", "withdrawn")),
        ("Grade", "grade", "text", ()),
    ]
    FEE_FIELDS = [
        ("Student ID", "student_id", "text", ()),
        ("Amount", "amount", "text", ()),
        ("Payment date (YYYY-MM-DD)", "paid_on", "text", ()),
        ("Method", "payment_method", "choice", ("Cash", "Card", "Bank transfer", "Online")),
        ("Reference", "reference", "text", ()),
        ("Notes", "notes", "text", ()),
    ]

    def __init__(self, master: tk.Misc, user: dict[str, Any], on_logout: Any) -> None:
        super().__init__(master, padding=14)
        self.user = user
        self.on_logout = on_logout
        self.dashboard = DashboardController()
        self._build()

    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Campus Administration", font=("Segoe UI", 20, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            header,
            text=f"{self.user['full_name']} ({self.user['role']})",
        ).grid(row=0, column=1, padx=12)
        ttk.Button(header, text="Log out", command=self._logout).grid(row=0, column=2)

        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=1, column=0, sticky="nsew")
        self.summary_tab = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(self.summary_tab, text="Overview")
        self._build_summary()
        self.notebook.add(
            RecordTab(
                self.notebook, "Students", StudentController(),
                [
                    ("id", "ID", 55), ("student_code", "Student code", 120), ("first_name", "First name", 120),
                    ("last_name", "Last name", 120), ("email", "Email", 190),
                    ("phone", "Phone", 115), ("status", "Status", 90),
                    ("admission_date", "Admitted", 110),
                ],
                self.STUDENT_FIELDS,
                can_delete=self.user["role"] == "admin",
            ),
            text="Students",
        )
        self.notebook.add(
            RecordTab(
                self.notebook, "Courses", CourseController(),
                [
                    ("id", "ID", 55), ("course_code", "Code", 100), ("name", "Course", 180),
                    ("department", "Department", 150), ("credits", "Credits", 75),
                    ("fee", "Fee", 90), ("is_active", "Active", 75),
                ],
                self.COURSE_FIELDS,
                can_delete=self.user["role"] == "admin",
            ),
            text="Courses",
        )
        self.notebook.add(
            RecordTab(
                self.notebook, "Enrollments", AcademicController(),
                [
                    ("id", "ID", 55), ("student_id", "Student ID", 80),
                    ("student_name", "Student", 150), ("course_name", "Course", 165),
                    ("academic_year", "Year", 90), ("semester", "Semester", 100),
                    ("enrolled_on", "Enrolled", 100), ("status", "Status", 90),
                    ("grade", "Grade", 70),
                ],
                self.ENROLLMENT_FIELDS,
                can_delete=self.user["role"] == "admin",
            ),
            text="Enrollments",
        )
        self.notebook.add(
            RecordTab(
                self.notebook, "Fee payments", FeeController(),
                [
                    ("paid_on", "Paid on", 100), ("student_code", "Student code", 110),
                    ("student_name", "Student", 155), ("amount", "Amount", 95),
                    ("payment_method", "Method", 120), ("reference", "Reference", 130),
                ],
                self.FEE_FIELDS,
                can_edit=False,
                can_delete=False,
                add_label="Record payment",
            ),
            text="Fee payments",
        )

    def _build_summary(self) -> None:
        self.summary_tab.columnconfigure(0, weight=1)
        ttk.Label(self.summary_tab, text="Overview", font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        self.stats = ttk.Label(self.summary_tab, text="Loading…", font=("Segoe UI", 14))
        self.stats.grid(row=1, column=0, sticky="w", pady=16)
        ttk.Button(self.summary_tab, text="Refresh overview", command=self._refresh_summary).grid(
            row=2, column=0, sticky="w"
        )
        ttk.Label(
            self.summary_tab,
            text="Use the tabs to maintain student profiles, course offerings, enrollments, grades, and fee receipts.",
            wraplength=800,
        ).grid(row=3, column=0, sticky="w", pady=(24, 0))
        self._refresh_summary()

    def _refresh_summary(self) -> None:
        try:
            summary = self.dashboard.summary()
        except mysql.connector.Error as error:
            self.stats.configure(text=f"Could not load overview: {error}")
            return
        self.stats.configure(
            text=(
                f"Students: {summary['students']}     "
                f"Active courses: {summary['courses']}     "
                f"Current enrollments: {summary['enrollments']}     "
                f"Fees collected: {summary['fees']:,.2f}"
            )
        )

    def _logout(self) -> None:
        if messagebox.askyesno("Log out", "End this session?", parent=self):
            self.destroy()
            self.on_logout()
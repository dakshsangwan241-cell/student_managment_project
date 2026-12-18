# Student Management System

A desktop student information system built with **Python, Tkinter, MySQL, OOP, and MVC**. It provides authenticated staff access to student profiles, courses, enrollments and grades, fee payment records, searching, and an overview dashboard.

## Features

- MVC separation: Tkinter views, workflow/validation controllers, and MySQL models.
- Passwords stored using salted PBKDF2-HMAC-SHA256 hashes; no default account.
- Parameterized SQL, transaction rollback on failed writes, indexed tables, and foreign-key constraints.
- Student and course create/read/update/delete workflows, enrollment and grade management, and append-only fee receipts.
- Input validation for dates, email, numeric values, statuses, and required fields.
- Searchable tables and summary counts/fee collection totals.

## Requirements

- Python 3.10 or later
- MySQL Server 8.x
- Tkinter (included with most standard Python installations; on Linux install the matching `python3-tk` package)

## Setup (Windows PowerShell)

1. Create a virtual environment and install the Python dependency:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

2. Apply the schema using a MySQL account that can create databases. From Command Prompt:

   ```cmd
   mysql -u root -p < database\schema.sql
   ```

   Optionally load the demo students, courses, and enrollment once:

   ```cmd
   mysql -u root -p < database\sample_data.sql
   ```

3. Configure the database credentials in the current PowerShell session:

   ```powershell
   $env:STUDENT_DB_HOST = "localhost"
   $env:STUDENT_DB_PORT = "3306"
   $env:STUDENT_DB_USER = "root"
   $env:STUDENT_DB_PASSWORD = "your-mysql-password"
   $env:STUDENT_DB_NAME = "student_management_app"
   ```

   The password is never committed to source. If `STUDENT_DB_PASSWORD` is not set, the desktop app asks for it in a masked prompt and `create_admin.py` asks in the terminal. The defaults are MySQL on localhost, user `root`, and database `student_management_app`. This dedicated database keeps any pre-existing `student_management` database and its records untouched.

4. Create the first account interactively and start the app:

   ```powershell
   python create_admin.py
   python main.py
   ```

   `create_admin.py` securely prompts for the password and creates an administrator by default. Choose `staff` when creating a limited-role staff login.

## Using the application

- **Students:** create and maintain student profiles. Student ID is visible in the table.
- **Courses:** maintain course catalogue entries and fees. Course ID is visible in the table.
- **Enrollments:** add a student/course pairing using those IDs, update its status or grade, and search by student or course.
- **Fee payments:** add payment receipts. Receipts are intentionally not editable or deletable through the UI to preserve a reliable payment history.
- **Overview:** refresh student, active-course, current-enrollment, and total-collected summaries.

Dates use `YYYY-MM-DD`. Database errors (for example duplicate codes, unknown foreign keys, or MySQL being unavailable) are shown in the UI rather than silently ignored.

## Project layout

```text
student_managment_project/
├── config.py
├── main.py
├── create_admin.py
├── dashboard_view.py
├── controllers/        # validation and application workflows
├── models/             # MySQL access and domain models
├── views/              # login view
└── database/
    ├── schema.sql
    └── sample_data.sql
```

The database schema is applied explicitly with the SQL scripts; the application does not silently alter or recreate an existing database at startup.

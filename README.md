# PlayArena Sports Academy – Back-Office System (Question 2)

A console-based Python + SQLite back-office management application built for **PlayArena Sports Academy** using Python's standard library (`sqlite3`, `abc`, `datetime`, `pathlib`, `contextlib`). It replaces error-prone flat spreadsheets with a normalized relational database, enforces business rules at both the SQL and OOP layers, and generates fee and batch occupancy reports.

---

## Objectives
- Design a normalized 3NF relational database (`Sport`, `Coach`, `Batch`, `Student`, `Enrollment`, `Payment`) with strict referential integrity (`PRAGMA foreign_keys = ON`).
- Implement an object-oriented domain layer (`Person`, `Reportable`, `Student`, `Coach`, `Batch`, `Enrollment`, `Payment`) demonstrating abstraction, encapsulation, inheritance, polymorphism, and Python-style method overloading.
- Provide a resilient menu-driven CLI (`main.py`) with parameterized SQLite queries, atomic transactions (`COMMIT` / `ROLLBACK`), custom exceptions, and operational reports.

---

## Key Features & Technologies
- **Language & Runtime:** Python 3.10+ (tested on Python 3.12.10) — standard library only, zero external packages.
- **Database:** SQLite (`sqlite3`) with `sqlite3.Row` row factory and `PRAGMA foreign_keys = ON` enforced per connection.
- **Validation & Business Rules:**
  - Batch capacity restricted to `5–30`, fee `> 0`, `end_date > start_date`.
  - Unique student email and one enrollment per `(student_id, batch_id)`.
  - Minimum student age `>= 5` years (`InvalidAgeError`), 10-digit phone validation, and mandatory emergency contact for students under 18.
  - Positive payment amounts (`> 0`) across `Cash`, `UPI`, and `Card`.
  - Atomic enrollment + first payment inside a single SQLite transaction (`BEGIN IMMEDIATE ... COMMIT / ROLLBACK`), raising `BatchFullError` or `DuplicateEnrollmentError` when appropriate.

---

## Project Folder Structure
```text
PlayArena-BackOffice/
├── main.py                              # Console application entry point & menu loop
├── schema.sql                           # DDL: tables, keys, CHECK/UNIQUE/DEFAULT constraints
├── seed.sql                             # Initial realistic fictional dataset
├── queries.sql                          # 10 assessment SQL queries (DML, DQL, aggregates, joins)
├── playarena.db                         # SQLite database initialized from schema.sql & seed.sql
├── README.md                            # Project overview, setup, and usage guide
├── app/
│   ├── __init__.py                      # Package exports
│   ├── db.py                            # Database connection manager, transactions & reports
│   ├── exceptions.py                    # Custom domain exceptions
│   └── models.py                        # OOP domain models & polymorphism demonstration
└── docs/
    ├── ER_Diagram.md                    # Mermaid ER diagram matching schema.sql
    ├── Normalisation.md                 # Step-by-step 1NF -> 2NF -> 3NF normalisation
    ├── SQL_Command_Types.md             # DDL/DML/DQL/DCL/TCL classification & GRANT/REVOKE
    ├── AI_Usage_Note.md                 # Honest AI assistance & verification disclosure
    ├── TEST_REPORT.md                   # End-to-end test results (35/35 passed)
    └── screenshots/                     # Captured console screenshots for all menu options
        ├── 01_add_student.png
        ├── 02_view_students.png
        ├── 03_update_student_phone.png
        ├── 04_delete_student.png
        ├── 05_enroll_student.png
        ├── 06_record_payment.png
        ├── 07_report_revenue_by_sport.png
        ├── 08_report_students_balance_due.png
        ├── 09_report_batch_occupancy.png
        ├── 10_reports_menu_and_exit.png
        └── 11_error_handling_and_rollback.png
```

---

## Setup & Running the Application

### 1. Prerequisites
- **Python 3.10+** (verified on **Python 3.12.10**) with standard-library `sqlite3` support.
- Check your installation:
  ```powershell
  python --version
  ```

### 2. Syntax / Bytecode Check (Optional)
```powershell
python -m compileall main.py app
```

### 3. Initialize and Seed the Database
When you run `main.py` for the first time, `ensure_database_ready()` automatically initializes `playarena.db` from `schema.sql` and seeds it from `seed.sql` if the `Sport` table does not exist or is empty (it skips re-seeding on subsequent launches).

To initialize or reset `playarena.db` manually via Python:
```powershell
python -c "from app.db import Database; db = Database(); db.initialize_database(); db.seed_database()"
```

### 4. Run the Console Application
```powershell
python main.py
```

---

## Console Menu Options
| Option | Action | Description |
|---|---|---|
| **1. Add Student** | `Database.add_student()` | Collects name, DOB (`YYYY-MM-DD`), email, 10-digit phone, city, and emergency contact (required if under 18), validates via `Student`, and prints the generated `student_id`. |
| **2. View Students** | `Database.get_students()` | Displays `student_id`, `name`, `age`, `email`, `phone`, and `city` in a formatted table (or a friendly message if empty). |
| **3. Update Student Phone** | `Database.update_student_phone()` | Validates a new 10-digit phone number through the `Student.phone` property setter and updates the student record. |
| **4. Delete Student** | `Database.delete_student()` | Explains foreign-key cascade removal of enrollments/payments, prompts for confirmation, and deletes the student. |
| **5. Enroll Student in Batch** | `Database.enroll_student()` | Verifies batch status (`Open`), capacity, and uniqueness; inserts `Enrollment` and first `Payment` in one atomic transaction (`COMMIT` on success, `ROLLBACK` on failure). |
| **6. Record Payment** | `Database.record_payment()` | Validates payment amount (`> 0`) and mode (`Cash`, `UPI`, `Card`) for an active/non-cancelled enrollment and records the payment. |
| **7. Reports** | Report submenu | Opens the Reports submenu: **1. Revenue by Sport** (`get_revenue_by_sport()`), **2. Students with Balance Due** (`get_students_with_balance()`), **3. Batch Occupancy** (`get_batch_occupancy()` with `Low <40%`, `Medium 40–79%`, `High >=80%`), and **0. Back to Main Menu**. |
| **0. Exit** | Exit loop | Displays a goodbye message and exits cleanly. |

---

## Running `queries.sql`
To execute the 10 assessment queries from `queries.sql` against a test database using the `sqlite3` CLI or Python:

- **With `sqlite3` CLI** (use a copy if you do not want Query 3/4 `UPDATE`/`DELETE` to alter `playarena.db`):
  ```powershell
  sqlite3 -header -column test_copy.db ".read schema.sql" ".read seed.sql" ".read queries.sql"
  ```
- **With Python:**
  ```powershell
  python -c "import sqlite3; from pathlib import Path; c = sqlite3.connect(':memory:'); c.execute('PRAGMA foreign_keys=ON'); c.executescript(Path('schema.sql').read_text()); c.executescript(Path('seed.sql').read_text()); print(c.execute('SELECT DISTINCT city FROM Student ORDER BY city;').fetchall())"
  ```

---

## Database Relationships
- `Sport (1) ──< (N) Batch` (`Batch.sport_id` → `Sport.sport_id`, `ON DELETE RESTRICT`)
- `Coach (1) ──< (N) Batch` (`Batch.coach_id` → `Coach.coach_id`, `ON DELETE RESTRICT`)
- `Student (1) ──< (N) Enrollment` (`Enrollment.student_id` → `Student.student_id`, `ON DELETE CASCADE`)
- `Batch (1) ──< (N) Enrollment` (`Enrollment.batch_id` → `Batch.batch_id`, `ON DELETE CASCADE`)
- `Enrollment (1) ──< (N) Payment` (`Payment.enrollment_id` → `Enrollment.enrollment_id`, `ON DELETE CASCADE`)

See [docs/ER_Diagram.md](docs/ER_Diagram.md) and [docs/Normalisation.md](docs/Normalisation.md) for the full ERD and 1NF–3NF walkthrough.

---

## Testing Summary
- **Result:** **35 passed, 0 failed** on Python 3.12.10 (plus bytecode compile check and database integrity checks on `playarena.db`: 6 tables, `PRAGMA foreign_keys = 1`, `PRAGMA foreign_key_check` = `0` violations).
- Full breakdown: [docs/TEST_REPORT.md](docs/TEST_REPORT.md).
- Console screenshots for all menu options, all three reports, and error/rollback handling are stored in `docs/screenshots/`.

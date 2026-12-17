# AI Usage Disclosure Note

## 1. AI Tool Used
- **Tool:** Antigravity (AI coding assistant)

---

## 2. Tasks Where AI Assisted
1. **SQL Schema, Seed Data & Assessment Queries:** Drafted `schema.sql`, `seed.sql`, and `queries.sql` covering all 6 tables, constraints (`CHECK`, `UNIQUE`, `DEFAULT`, `ON DELETE RESTRICT` / `CASCADE`), fictional seed data, and the 10 required SQL queries.
2. **Object-Oriented Domain Layer:** Drafted `app/__init__.py`, `app/exceptions.py`, and `app/models.py` (`Person`, `Reportable`, `Student`, `Coach`, `Batch`, `Enrollment`, `Payment`, and `demonstrate_polymorphism`).
3. **Database Connectivity & CLI Application:** Drafted `app/db.py` (`Database` class with parameterized queries, context-managed connections, and atomic `enroll_student()` transactions) and `main.py` (menu loop, exception handling, and formatted reports).
4. **Verification, Screenshot Capture & Documentation:** Wrote automated unit/database/CLI test scripts, captured console output screenshots into `docs/screenshots/`, and compiled `README.md` and `docs/` documentation.

---

## 3. Representative Prompts Used
1. *"Create schema.sql, seed.sql, and queries.sql for PlayArena Sports Academy with all constraints, realistic fictional data, and the 10 assessment queries, and test them against a temporary SQLite database."*
2. *"Create app/__init__.py, app/models.py, and app/exceptions.py for Question 2, Part D using only Python standard-library modules (`abc`, `datetime`, `sqlite3`)."*
3. *"Create app/db.py implementing the Database class connected to playarena.db with `PRAGMA foreign_keys = ON`, `sqlite3.Row`, parameterized queries, and atomic transaction handling in `enroll_student()`."*
4. *"Create main.py for Question 2, Part F with the PlayArena console menu, report submenu, and exception handling (`ValueError`, `sqlite3.IntegrityError`, `BatchFullError`, `InvalidAgeError`, `DuplicateEnrollmentError`)."*
5. *"Verify with Python 3.12.10 (`compileall`, `playarena.db` integrity, all menu options, invalid inputs, and transaction rollback), capture console screenshots in `docs/screenshots/`, and generate `docs/TEST_REPORT.md`."*

---

## 4. Manual Inspection & Testing Performed
- **SQL Verification:** Before Python 3.12.10 was installed, all SQL files were initially validated against a temporary SQLite database via Node's built-in `node:sqlite` (`PRAGMA foreign_keys = 1`, `0` foreign-key check violations, all 10 queries, and negative constraint tests).
- **Python 3.12.10 Verification:** Once Python 3.12.10 was installed:
  - Ran `python -m compileall main.py app` (exit code `0`).
  - Initialized and verified `playarena.db` (`6` tables, `PRAGMA foreign_keys = 1`, `0` `PRAGMA foreign_key_check` violations, seed counts `Sport: 5, Coach: 5, Batch: 8, Student: 18, Enrollment: 24, Payment: 24`).
  - Executed **35 automated tests** across `app/models.py`, `app/db.py`, and `main.py` using isolated temporary test databases (`35 passed, 0 failed`), documented in [TEST_REPORT.md](TEST_REPORT.md).
  - Visually inspected generated console screenshots in `docs/screenshots/`.

---

## 5. Issues Discovered and Corrected
1. **Dictionary `None` handling in `from_row()` (`app/models.py`):** Updated `Batch.from_row()` and `Enrollment.from_row()` so dictionary rows containing explicit `None` values for optional `enrolled_count` or `status` safely fall back to `0` and `'Open'` / `'Active'` rather than raising `ValueError`.
2. **Test assertion correction during CLI testing:** In the automated test harness (`run_all_tests.py`), the Option 6 assertion initially expected `Payment ID 25`; executing Option 5 (`Enroll Student in Batch`) had already created `Payment ID 25` for the first payment inside the same transaction, so Option 6's subsequent payment received `Payment ID 26`.
3. **Email truncation in `View Students` (`main.py`):** Visual review of `docs/screenshots/02_view_students.png` caught that 33-character emails such as `meera.subramanian@student.example` were truncated to `meera.subramanian@student.examp`. Widened the `Email` column in `handle_view_students()` from `32` to `35` characters (`[:34]`), then re-ran `compileall`, all `35` tests (`35 passed, 0 failed`), and screenshot generation.

---

## 6. Testing Evidence
- See [TEST_REPORT.md](TEST_REPORT.md) for the full 35-test breakdown (`35 passed, 0 failed`) and [screenshots/](screenshots/) for all 11 console output screenshots.

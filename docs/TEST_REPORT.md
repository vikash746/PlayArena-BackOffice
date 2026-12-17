# PlayArena Sports Academy – Back-Office Test Report

## 1. Test Environment
- **Python Version:** Python 3.12.10 (standard library only: `abc`, `collections.abc`, `contextlib`, `datetime`, `pathlib`, `sqlite3`)
- **Database Engine:** SQLite (`sqlite3` module)
- **Primary Database File:** `playarena.db` (seeded from `schema.sql` and `seed.sql`; preserved intact)
- **Destructive & CLI Test Databases:** Executed against isolated temporary SQLite databases so original seed records in `playarena.db` remained unmodified.

---

## 2. Syntax & Bytecode Compilation
Command executed:
```powershell
python -m compileall main.py app
```
- **Result:** Passed (exit code `0`) for `main.py`, `app/__init__.py`, `app/db.py`, `app/exceptions.py`, and `app/models.py`.

---

## 3. Database Initialization & Integrity (`playarena.db`)
Initialized via `Database.initialize_database()` (`schema.sql`) and `Database.seed_database()` (`seed.sql`):

| Check | Expected | Observed | Status |
|---|---|---|---|
| `PRAGMA foreign_keys;` | `1` (enabled) | `1` | PASS |
| Tables created | 6 tables (`Batch`, `Coach`, `Enrollment`, `Payment`, `Sport`, `Student`) | `['Batch', 'Coach', 'Enrollment', 'Payment', 'Sport', 'Student']` | PASS |
| `Sport` row count | `>= 5` | `5` | PASS |
| `Coach` row count | `>= 4` | `5` | PASS |
| `Batch` row count | `>= 6` | `8` | PASS |
| `Student` row count | `>= 15` | `18` | PASS |
| `Enrollment` row count | `>= 20` | `24` | PASS |
| `Payment` row count | `>= 20` | `24` | PASS |
| `PRAGMA foreign_key_check;` | `0` violations | `0` violations | PASS |

---

## 4. OOP, Database & CLI Test Results (`35 / 35` Passed)

### A. OOP & Model Validation Tests (Isolated `test_unit.db`)
| # | Test Case | Expected Behaviour | Result |
|---|---|---|---|
| 1 | Direct `Person` instantiation | Raises `TypeError` (abstract base class) | PASS |
| 2 | Direct `Reportable` instantiation | Raises `TypeError` (abstract interface) | PASS |
| 3 | `Student.phone` setter with `< 10` digits | Raises `ValueError` | PASS |
| 4 | `Student.phone` setter with `10` numeric digits | Updates private `__phone` attribute | PASS |
| 5 | `Student` under `MIN_AGE` (`5` years) | Raises `InvalidAgeError` | PASS |
| 6 | Under-18 `Student` without emergency contact | Raises `ValueError` | PASS |
| 7 | `Payment.calculate_amount` variants | `6000.0`, `5400.0` (10% discount), `4900.0` (10% + 500 scholarship) | PASS |
| 8 | `demonstrate_polymorphism([Student, Coach])` | Calls `get_role()` on all and `generate_report()` on `Reportable` | PASS |

### B. Transaction, Constraint & Cascade Tests (Isolated `test_unit.db`)
| # | Test Case | Expected Behaviour | Result |
|---|---|---|---|
| 9 | `enroll_student()` with negative payment (`-100`) | Raises `ValueError` and rolls back both `Enrollment` (`24 -> 24`) and `Payment` (`24 -> 24`) | PASS |
| 10 | `enroll_student()` duplicate `(student_id, batch_id)` | Raises `DuplicateEnrollmentError` | PASS |
| 11 | `enroll_student()` when batch reaches capacity (`5/5`) | Auto-marks batch `'Full'`; 6th enrollment raises `BatchFullError` | PASS |
| 12 | `delete_student(1)` cascade delete | Deletes student and cascades `Enrollment` (`3 -> 0`) and `Payment` (`4 -> 0`) | PASS |

### C. Console Application (`main.py`) End-to-End Tests (Isolated `test_cli.db`, `test_empty.db`, and `playarena.db`)
| # | Menu Option / Scenario | Observed Output / Behaviour | Result |
|---|---|---|---|
| 13 | CLI process exit status | Exited cleanly with code `0`, empty `stderr` | PASS |
| 14 | First launch auto-setup | Initialized and seeded empty target database once | PASS |
| 15 | Invalid main menu choice (`99`) | Printed `"Invalid choice. Please select an option between 0 and 7."` | PASS |
| 16 | Option 1 – Invalid age (`2024-06-01`) | Caught `InvalidAgeError` cleanly without crashing | PASS |
| 17 | Option 1 – Invalid phone (`12345`) | Caught `ValueError` cleanly without crashing | PASS |
| 18 | Option 1 – Duplicate email | Caught `sqlite3.IntegrityError` cleanly without crashing | PASS |
| 19 | Option 1 – Valid student (`Nikhil Menon`) | Added student with generated `Student ID: 19` | PASS |
| 20 | Option 2 – View Students | Displayed formatted student table including `Nikhil Menon` and `Arjun Kulkarni` | PASS |
| 21 | Option 3 – Update Student Phone | Validated and updated `Student ID 19` phone to `9876599919` | PASS |
| 22 | Option 5 – Invalid payment (`-500`) | Rolled back transaction and printed rollback message | PASS |
| 23 | Option 5 – Valid enrollment (`Student 19`, `Batch 5`) | Created `Enrollment ID 25` and first `Payment ID 25` (`Rs. 2000.00`, `UPI`) | PASS |
| 24 | Option 5 – Duplicate enrollment | Caught `DuplicateEnrollmentError` | PASS |
| 25 | Option 6 – Invalid payment mode (`Crypto`) | Caught `ValueError` for invalid payment mode | PASS |
| 26 | Option 6 – Missing enrollment (`999`) | Caught `ValueError` (`Enrollment #999 does not exist.`) | PASS |
| 27 | Option 6 – Valid payment (`Enrollment 25`) | Created `Payment ID 26` (`Rs. 2800.00`, `Card`) | PASS |
| 28 | Option 7 → 1 – Revenue by Sport | Displayed sorted sport revenue table | PASS |
| 29 | Option 7 → 2 – Students with Balance Due | Displayed fee, paid, and balance due rows | PASS |
| 30 | Option 7 → 3 – Batch Occupancy | Displayed occupancy `%` and `Low` / `Medium` / `High` classifications | PASS |
| 31 | Option 4 – Delete Student (`19`, `yes`) | Confirmed cascade warning and deleted student + cascaded records | PASS |
| 32 | Option 0 – Exit | Displayed friendly goodbye message and exited loop | PASS |
| 33 | Second launch on existing DB | Skipped initialization and seeding (no duplicate seed rows) | PASS |
| 34 | Direct `python main.py` on `playarena.db` | Exited `0`; seed counts preserved (`5, 5, 8, 18, 24, 24`) | PASS |
| 35 | Option 2 – Empty `Student` table | Displayed `"No students found in the database."` | PASS |

---

## 5. Issue Found & Fixed During Verification
- **Visual truncation in `View Students` table (`main.py`):** During inspection of `docs/screenshots/02_view_students.png`, emails longer than 31 characters (such as `meera.subramanian@student.example`, 33 chars) were truncated to `meera.subramanian@student.examp`. Widened the `Email` column in `handle_view_students()` from `32` to `35` characters (`[:34]`), then re-ran `compileall`, all `35` automated tests, and screenshot capture.
- **No remaining failures or open issues.**

---

## 6. Console Screenshots Captured (`docs/screenshots/`)
All screenshots were generated from genuine `main.py` console output:
1. `docs/screenshots/01_add_student.png` — Startup initialization + Main Menu + Option 1 (`Add Student`)
2. `docs/screenshots/02_view_students.png` — Option 2 (`View Students`)
3. `docs/screenshots/03_update_student_phone.png` — Option 3 (`Update Student Phone`)
4. `docs/screenshots/04_delete_student.png` — Option 4 (`Delete Student` with cascade confirmation)
5. `docs/screenshots/05_enroll_student.png` — Option 5 (`Enroll Student in Batch`)
6. `docs/screenshots/06_record_payment.png` — Option 6 (`Record Payment`)
7. `docs/screenshots/07_report_revenue_by_sport.png` — Option 7 → Report 1 (`Revenue by Sport`)
8. `docs/screenshots/08_report_students_balance_due.png` — Option 7 → Report 2 (`Students with Balance Due`)
9. `docs/screenshots/09_report_batch_occupancy.png` — Option 7 → Report 3 (`Batch Occupancy`)
10. `docs/screenshots/10_reports_menu_and_exit.png` — Reports submenu + Option 0 (`Exit`)
11. `docs/screenshots/11_error_handling_and_rollback.png` — Invalid menu choice, `InvalidAgeError`, `DuplicateEnrollmentError`, and transaction rollback

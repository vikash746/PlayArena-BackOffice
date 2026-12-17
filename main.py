"""Console back-office application for PlayArena Sports Academy (Question 2, Part F)."""

import sqlite3

from app.db import Database
from app.exceptions import (
    BatchFullError,
    DuplicateEnrollmentError,
    InvalidAgeError,
)


MAIN_MENU = """
========================================
       PLAYARENA SPORTS ACADEMY
          BACK-OFFICE SYSTEM
========================================
1. Add Student
2. View Students
3. Update Student Phone
4. Delete Student
5. Enroll Student in Batch
6. Record Payment
7. Reports
0. Exit
"""

REPORTS_MENU = """
----------------------------------------
             REPORTS MENU
----------------------------------------
1. Revenue by Sport
2. Students with Balance Due
3. Batch Occupancy
0. Back to Main Menu
"""


def ensure_database_ready(db: Database) -> None:
    """Initialize schema and seed data once if tables or seed rows do not exist."""
    table_row = db.fetch_one(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?;",
        ("Sport",),
    )
    if table_row is None:
        db.initialize_database()
        db.seed_database()
        print("Database initialized and seeded with initial PlayArena data.")
        return

    count_row = db.fetch_one("SELECT COUNT(*) AS cnt FROM Sport;")
    if count_row is not None and count_row["cnt"] == 0:
        db.seed_database()
        print("Empty database detected; initial PlayArena seed data loaded.")


def _prompt_text(label: str, *, required: bool = True) -> str | None:
    """Read trimmed text from stdin; enforce non-empty input when required."""
    value = input(label).strip()
    if not value:
        if required:
            raise ValueError("Input cannot be blank.")
        return None
    return value


def _prompt_int(label: str) -> int:
    """Read a positive or general integer from stdin with a clear error message."""
    raw = input(label).strip()
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"Invalid whole number: '{raw}'.") from exc


def _prompt_float(label: str) -> float:
    """Read a numeric amount from stdin with a clear error message."""
    raw = input(label).strip()
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"Invalid numeric amount: '{raw}'.") from exc


def handle_add_student(db: Database) -> None:
    """Option 1: Collect student details, validate, and insert into database."""
    print("\n--- Add Student ---")
    try:
        name = _prompt_text("Student Name: ")
        dob = _prompt_text("Date of Birth (YYYY-MM-DD): ")
        email = _prompt_text("Email: ")
        phone = _prompt_text("Phone (10 digits): ")
        city = _prompt_text("City: ")
        print("Emergency contact (required if student is under 18; press Enter to skip for adults):")
        ec_name = _prompt_text("Emergency Contact Name: ", required=False)
        ec_phone = _prompt_text("Emergency Contact Phone (10 digits): ", required=False)

        student = db.add_student(
            name=name,
            date_of_birth=dob,
            email=email,
            phone=phone,
            city=city,
            emergency_contact_name=ec_name,
            emergency_contact_phone=ec_phone,
        )
    except InvalidAgeError as exc:
        print(f"Age validation error: {exc}")
    except ValueError as exc:
        print(f"Invalid input: {exc}")
    except sqlite3.IntegrityError as exc:
        print(f"Database constraint error (e.g., duplicate email): {exc}")
    except sqlite3.Error as exc:
        print(f"Database error while adding student: {exc}")
    else:
        print(
            f"Success! Added student '{student.name}' with Student ID: {student.student_id}."
        )
    finally:
        print("Returning to main menu...")


def handle_view_students(db: Database) -> None:
    """Option 2: Fetch and display all students in a formatted table."""
    print("\n--- View Students ---")
    try:
        students = db.get_students()
    except sqlite3.Error as exc:
        print(f"Database error while loading students: {exc}")
    else:
        if not students:
            print("No students found in the database.")
            return

        header = (
            f"{'ID':<4} {'Name':<22} {'Age':>3}  {'Email':<35} {'Phone':<12} {'City':<14}"
        )
        print(header)
        print("-" * len(header))
        for student in students:
            print(
                f"{student.student_id:<4} "
                f"{student.name[:21]:<22} "
                f"{student.age:>3}  "
                f"{student.email[:34]:<35} "
                f"{student.phone:<12} "
                f"{student.city[:13]:<14}"
            )
    finally:
        print()


def handle_update_student_phone(db: Database) -> None:
    """Option 3: Validate and update an existing student's phone number."""
    print("\n--- Update Student Phone ---")
    try:
        student_id = _prompt_int("Student ID: ")
        new_phone = _prompt_text("New Phone (10 digits): ")
        updated = db.update_student_phone(student_id, new_phone)
    except ValueError as exc:
        print(f"Invalid input: {exc}")
    except sqlite3.IntegrityError as exc:
        print(f"Database constraint error: {exc}")
    except sqlite3.Error as exc:
        print(f"Database error while updating phone: {exc}")
    else:
        if updated:
            print(f"Success! Phone number updated for Student ID {student_id}.")
        else:
            print(f"No student found with Student ID {student_id}.")
    finally:
        print("Returning to main menu...")


def handle_delete_student(db: Database) -> None:
    """Option 4: Confirm and delete a student (cascading enrollments and payments)."""
    print("\n--- Delete Student ---")
    try:
        student_id = _prompt_int("Student ID to delete: ")
        print(
            "Note: Deleting a student will also automatically delete all of their "
            "enrollments and associated payments via configured foreign-key cascades "
            "(ON DELETE CASCADE)."
        )
        confirm = (_prompt_text("Confirm deletion? (yes/no): ") or "").lower()
        if confirm not in ("y", "yes"):
            print("Deletion cancelled.")
            return

        deleted = db.delete_student(student_id)
    except ValueError as exc:
        print(f"Invalid input: {exc}")
    except sqlite3.IntegrityError as exc:
        print(f"Database constraint error: {exc}")
    except sqlite3.Error as exc:
        print(f"Database error while deleting student: {exc}")
    else:
        if deleted:
            print(
                f"Success! Student ID {student_id} and any cascaded enrollments/payments "
                "were deleted."
            )
        else:
            print(f"No student found with Student ID {student_id}.")
    finally:
        print("Returning to main menu...")


def handle_enroll_student(db: Database) -> None:
    """Option 5: Enroll a student in a batch and record first payment in one transaction."""
    print("\n--- Enroll Student in Batch ---")
    try:
        student_id = _prompt_int("Student ID: ")
        batch_id = _prompt_int("Batch ID: ")
        first_payment = _prompt_float("First Payment Amount: ")
        mode = _prompt_text("Payment Mode (Cash / UPI / Card): ")

        enrollment, payment = db.enroll_student(
            student_id=student_id,
            batch_id=batch_id,
            first_payment_amount=first_payment,
            payment_mode=mode,
        )
    except BatchFullError as exc:
        print(f"Batch unavailable: {exc}")
    except DuplicateEnrollmentError as exc:
        print(f"Duplicate enrollment rejected: {exc}")
    except ValueError as exc:
        print(f"Invalid input (transaction rolled back if started): {exc}")
    except sqlite3.IntegrityError as exc:
        print(f"Database constraint error (transaction rolled back): {exc}")
    except sqlite3.Error as exc:
        print(f"Database error during enrollment (transaction rolled back): {exc}")
    else:
        print(
            f"Success! Enrollment ID {enrollment.enrollment_id} created for "
            f"Student #{enrollment.student_id} in Batch #{enrollment.batch_id}."
        )
        print(
            f"First payment recorded: Payment ID {payment.payment_id}, "
            f"Amount Rs. {payment.amount:.2f} via {payment.mode}."
        )
    finally:
        print("Returning to main menu...")


def handle_record_payment(db: Database) -> None:
    """Option 6: Record an additional fee payment for an existing enrollment."""
    print("\n--- Record Payment ---")
    try:
        enrollment_id = _prompt_int("Enrollment ID: ")
        amount = _prompt_float("Payment Amount: ")
        mode = _prompt_text("Payment Mode (Cash / UPI / Card): ")

        payment = db.record_payment(
            enrollment_id=enrollment_id,
            amount=amount,
            mode=mode,
        )
    except ValueError as exc:
        print(f"Invalid input: {exc}")
    except sqlite3.IntegrityError as exc:
        print(f"Database constraint error: {exc}")
    except sqlite3.Error as exc:
        print(f"Database error while recording payment: {exc}")
    else:
        print(
            f"Success! Payment ID {payment.payment_id} recorded for "
            f"Enrollment #{payment.enrollment_id}: Rs. {payment.amount:.2f} "
            f"({payment.mode}) on {payment.payment_date.isoformat()}."
        )
    finally:
        print("Returning to main menu...")


def show_revenue_by_sport_report(db: Database) -> None:
    """Display total revenue collected per sport."""
    print("\n--- Report: Revenue by Sport ---")
    try:
        rows = db.get_revenue_by_sport()
    except sqlite3.Error as exc:
        print(f"Database error loading revenue report: {exc}")
    else:
        if not rows:
            print("No revenue records available.")
            return

        header = f"{'Sport':<16} {'Enrollments':>12} {'Total Revenue (Rs.)':>22}"
        print(header)
        print("-" * len(header))
        for row in rows:
            print(
                f"{row['sport_name']:<16} "
                f"{row['enrollment_count']:>12} "
                f"{row['total_revenue']:>22.2f}"
            )
    finally:
        print()


def show_students_with_balance_report(db: Database) -> None:
    """Display students with pending fee balances."""
    print("\n--- Report: Students with Balance Due ---")
    try:
        rows = db.get_students_with_balance()
    except sqlite3.Error as exc:
        print(f"Database error loading balance due report: {exc}")
    else:
        if not rows:
            print("All non-cancelled enrollments are fully paid.")
            return

        header = (
            f"{'ID':<4} {'Student Name':<22} {'Batch':<10} {'Sport':<12} "
            f"{'Fee':>10} {'Paid':>10} {'Balance':>10}"
        )
        print(header)
        print("-" * len(header))
        for row in rows:
            print(
                f"{row['student_id']:<4} "
                f"{row['student_name'][:21]:<22} "
                f"{row['batch_code']:<10} "
                f"{row['sport_name'][:11]:<12} "
                f"{row['batch_fee']:>10.2f} "
                f"{row['total_paid']:>10.2f} "
                f"{row['balance_due']:>10.2f}"
            )
    finally:
        print()


def show_batch_occupancy_report(db: Database) -> None:
    """Display batch occupancy percentages and Low/Medium/High classifications."""
    print("\n--- Report: Batch Occupancy ---")
    try:
        batches = db.get_batch_occupancy()
    except sqlite3.Error as exc:
        print(f"Database error loading batch occupancy report: {exc}")
    else:
        if not batches:
            print("No batches found.")
            return

        header = (
            f"{'Batch':<10} {'Sport':<12} {'Coach':<16} {'Timing':<18} "
            f"{'Enr/Cap':>8} {'Occ %':>7} {'Level':<8} {'Status':<8}"
        )
        print(header)
        print("-" * len(header))
        for batch in batches:
            enr_cap = f"{batch.enrolled_count}/{batch.capacity}"
            pct = batch.occupancy_percent()
            level = batch.occupancy_band()
            print(
                f"{batch.batch_code:<10} "
                f"{(batch.sport_name or '-')[:11]:<12} "
                f"{(batch.coach_name or '-')[:15]:<16} "
                f"{batch.timing[:17]:<18} "
                f"{enr_cap:>8} "
                f"{pct:>6.1f}% "
                f"{level:<8} "
                f"{batch.status:<8}"
            )
    finally:
        print()


def handle_reports_menu(db: Database) -> None:
    """Option 7: Run the Reports submenu loop until the user chooses 0."""
    report_actions = {
        "1": show_revenue_by_sport_report,
        "2": show_students_with_balance_report,
        "3": show_batch_occupancy_report,
    }
    while True:
        print(REPORTS_MENU)
        choice = input("Select a report option (0-3): ").strip()
        if choice == "0":
            return
        action = report_actions.get(choice)
        if action is None:
            print("Invalid report option. Please enter 1, 2, 3, or 0.")
            continue
        action(db)


def main() -> None:
    """Run the PlayArena Sports Academy back-office console menu loop."""
    db = Database()
    try:
        ensure_database_ready(db)
    except (OSError, sqlite3.Error) as exc:
        print(f"Failed to prepare database: {exc}")
        return

    menu_actions = {
        "1": handle_add_student,
        "2": handle_view_students,
        "3": handle_update_student_phone,
        "4": handle_delete_student,
        "5": handle_enroll_student,
        "6": handle_record_payment,
        "7": handle_reports_menu,
    }

    while True:
        print(MAIN_MENU)
        try:
            choice = input("Enter your choice (0-7): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting PlayArena Back-Office System. Goodbye!")
            break

        if choice == "0":
            print("Thank you for using PlayArena Sports Academy Back-Office System. Goodbye!")
            break

        action = menu_actions.get(choice)
        if action is None:
            print("Invalid choice. Please select an option between 0 and 7.")
            continue

        try:
            action(db)
        except (EOFError, KeyboardInterrupt):
            print("\nInput cancelled. Returning to main menu.")


if __name__ == "__main__":
    main()

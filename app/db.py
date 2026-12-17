"""SQLite database connectivity and data-access layer for PlayArena Sports Academy."""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
import sqlite3

from .exceptions import BatchFullError, DuplicateEnrollmentError
from .models import Batch, Enrollment, Payment, Student

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = PROJECT_ROOT / "playarena.db"
DEFAULT_SCHEMA_PATH = PROJECT_ROOT / "schema.sql"
DEFAULT_SEED_PATH = PROJECT_ROOT / "seed.sql"


class Database:
    """Manages SQLite connections, transactions, CRUD operations, and reports."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        """Initialise the Database manager targeting playarena.db in project root."""
        self.db_path = str(DEFAULT_DB_PATH if db_path is None else db_path)

    def _create_connection(self) -> sqlite3.Connection:
        """Open a SQLite connection with foreign keys enabled and sqlite3.Row factory."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    @contextmanager
    def get_connection(self) -> Iterator[sqlite3.Connection]:
        """Yield a managed SQLite connection that commits/rolls back and always closes."""
        conn = self._create_connection()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize_database(self, schema_path: str | Path | None = None) -> None:
        """Create all tables and constraints from schema.sql."""
        path = Path(DEFAULT_SCHEMA_PATH if schema_path is None else schema_path)
        sql_script = path.read_text(encoding="utf-8")
        with self.get_connection() as conn:
            conn.executescript(sql_script)

    def seed_database(self, seed_path: str | Path | None = None) -> None:
        """Populate the database with initial data from seed.sql."""
        path = Path(DEFAULT_SEED_PATH if seed_path is None else seed_path)
        sql_script = path.read_text(encoding="utf-8")
        with self.get_connection() as conn:
            conn.executescript(sql_script)

    def execute_query(self, sql: str, params: tuple | list = ()) -> int:
        """Execute a parameterized INSERT, UPDATE, or DELETE query and return affected rows."""
        with self.get_connection() as conn:
            cursor = conn.execute(sql, params)
            return cursor.rowcount

    def fetch_all(self, sql: str, params: tuple | list = ()) -> list[sqlite3.Row]:
        """Execute a parameterized SELECT query and return all matching rows."""
        with self.get_connection() as conn:
            cursor = conn.execute(sql, params)
            return cursor.fetchall()

    def fetch_one(self, sql: str, params: tuple | list = ()) -> sqlite3.Row | None:
        """Execute a parameterized SELECT query and return the first row or None."""
        with self.get_connection() as conn:
            cursor = conn.execute(sql, params)
            return cursor.fetchone()

    def add_student(
        self,
        name: str,
        date_of_birth: str,
        email: str,
        phone: str,
        city: str,
        emergency_contact_name: str | None = None,
        emergency_contact_phone: str | None = None,
    ) -> Student:
        """Validate student details via the Student model and insert into Student table."""
        student = Student(
            name=name,
            email=email,
            phone=phone,
            date_of_birth=date_of_birth,
            city=city,
            emergency_contact_name=emergency_contact_name,
            emergency_contact_phone=emergency_contact_phone,
        )
        sql = """
            INSERT INTO Student (
                student_name,
                date_of_birth,
                email,
                phone,
                city,
                emergency_contact_name,
                emergency_contact_phone
            )
            VALUES (?, ?, ?, ?, ?, ?, ?);
        """
        params = (
            student.name,
            student.date_of_birth.isoformat(),
            student.email,
            student.phone,
            student.city,
            student.emergency_contact_name,
            student.emergency_contact_phone,
        )
        with self.get_connection() as conn:
            cursor = conn.execute(sql, params)
            student.student_id = cursor.lastrowid
        return student

    def get_students(self) -> list[Student]:
        """Return all students from the database as Student model instances."""
        sql = """
            SELECT
                student_id,
                student_name,
                date_of_birth,
                email,
                phone,
                city,
                emergency_contact_name,
                emergency_contact_phone
            FROM Student
            ORDER BY student_name ASC, student_id ASC;
        """
        rows = self.fetch_all(sql)
        return [Student.from_row(row) for row in rows]

    def update_student_phone(self, student_id: int, new_phone: str) -> bool:
        """Validate new_phone via Student model setter and update the database record."""
        row = self.fetch_one(
            """
            SELECT
                student_id,
                student_name,
                date_of_birth,
                email,
                phone,
                city,
                emergency_contact_name,
                emergency_contact_phone
            FROM Student
            WHERE student_id = ?;
            """,
            (student_id,),
        )
        if row is None:
            return False

        student = Student.from_row(row)
        student.phone = new_phone

        affected = self.execute_query(
            "UPDATE Student SET phone = ? WHERE student_id = ?;",
            (student.phone, student_id),
        )
        return affected > 0

    def delete_student(self, student_id: int) -> bool:
        """Delete a student by ID (cascades to enrollments and payments)."""
        affected = self.execute_query(
            "DELETE FROM Student WHERE student_id = ?;",
            (student_id,),
        )
        return affected > 0

    def enroll_student(
        self,
        student_id: int,
        batch_id: int,
        first_payment_amount: float,
        payment_mode: str,
        enrollment_date: str | None = None,
        payment_date: str | None = None,
    ) -> tuple[Enrollment, Payment]:
        """Enroll a student and record their first payment atomically in one transaction."""
        enrollment = Enrollment(
            student_id=student_id,
            batch_id=batch_id,
            enrollment_date=enrollment_date,
            status="Active",
        )

        conn = self._create_connection()
        try:
            conn.execute("BEGIN IMMEDIATE;")

            student_row = conn.execute(
                "SELECT student_id FROM Student WHERE student_id = ?;",
                (enrollment.student_id,),
            ).fetchone()
            if student_row is None:
                raise ValueError(f"Student #{enrollment.student_id} does not exist.")

            batch_row = conn.execute(
                """
                SELECT batch_id, batch_code, capacity, fee, status
                FROM Batch
                WHERE batch_id = ?;
                """,
                (enrollment.batch_id,),
            ).fetchone()
            if batch_row is None:
                raise ValueError(f"Batch #{enrollment.batch_id} does not exist.")

            if batch_row["status"] != "Open":
                raise BatchFullError(
                    f"Batch {batch_row['batch_code']} is '{batch_row['status']}' and not open for enrollment."
                )

            count_row = conn.execute(
                """
                SELECT COUNT(*) AS active_count
                FROM Enrollment
                WHERE batch_id = ? AND status = 'Active';
                """,
                (enrollment.batch_id,),
            ).fetchone()
            active_count = count_row["active_count"] if count_row is not None else 0

            if active_count >= batch_row["capacity"]:
                raise BatchFullError(
                    f"Batch {batch_row['batch_code']} has reached its capacity of {batch_row['capacity']}."
                )

            existing = conn.execute(
                """
                SELECT enrollment_id
                FROM Enrollment
                WHERE student_id = ? AND batch_id = ?;
                """,
                (enrollment.student_id, enrollment.batch_id),
            ).fetchone()
            if existing is not None:
                raise DuplicateEnrollmentError(
                    f"Student #{enrollment.student_id} is already enrolled in Batch {batch_row['batch_code']}."
                )

            try:
                enr_cursor = conn.execute(
                    """
                    INSERT INTO Enrollment (student_id, batch_id, enrollment_date, status)
                    VALUES (?, ?, ?, ?);
                    """,
                    (
                        enrollment.student_id,
                        enrollment.batch_id,
                        enrollment.enrollment_date.isoformat(),
                        enrollment.status,
                    ),
                )
            except sqlite3.IntegrityError as exc:
                if "UNIQUE" in str(exc).upper():
                    raise DuplicateEnrollmentError(
                        f"Student #{enrollment.student_id} is already enrolled in Batch #{enrollment.batch_id}."
                    ) from exc
                raise

            enrollment.enrollment_id = enr_cursor.lastrowid

            payment = Payment(
                enrollment_id=enrollment.enrollment_id,
                amount=first_payment_amount,
                mode=payment_mode,
                payment_date=payment_date,
            )

            pay_cursor = conn.execute(
                """
                INSERT INTO Payment (enrollment_id, amount, payment_date, mode)
                VALUES (?, ?, ?, ?);
                """,
                (
                    payment.enrollment_id,
                    payment.amount,
                    payment.payment_date.isoformat(),
                    payment.mode,
                ),
            )
            payment.payment_id = pay_cursor.lastrowid

            if active_count + 1 >= batch_row["capacity"]:
                conn.execute(
                    "UPDATE Batch SET status = 'Full' WHERE batch_id = ?;",
                    (enrollment.batch_id,),
                )

            conn.commit()
            return enrollment, payment
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def record_payment(
        self,
        enrollment_id: int,
        amount: float,
        mode: str,
        payment_date: str | None = None,
    ) -> Payment:
        """Validate and insert a fee payment for an existing non-cancelled enrollment."""
        payment = Payment(
            enrollment_id=enrollment_id,
            amount=amount,
            mode=mode,
            payment_date=payment_date,
        )
        with self.get_connection() as conn:
            enr_row = conn.execute(
                "SELECT enrollment_id, status FROM Enrollment WHERE enrollment_id = ?;",
                (payment.enrollment_id,),
            ).fetchone()
            if enr_row is None:
                raise ValueError(f"Enrollment #{payment.enrollment_id} does not exist.")
            if enr_row["status"] == "Cancelled":
                raise ValueError(
                    f"Cannot record payment for cancelled Enrollment #{payment.enrollment_id}."
                )

            cursor = conn.execute(
                """
                INSERT INTO Payment (enrollment_id, amount, payment_date, mode)
                VALUES (?, ?, ?, ?);
                """,
                (
                    payment.enrollment_id,
                    payment.amount,
                    payment.payment_date.isoformat(),
                    payment.mode,
                ),
            )
            payment.payment_id = cursor.lastrowid
        return payment

    def get_revenue_by_sport(self) -> list[sqlite3.Row]:
        """Return total fee revenue collected per sport, ordered highest first."""
        sql = """
            SELECT
                sp.sport_id,
                sp.sport_name,
                COUNT(DISTINCT e.enrollment_id) AS enrollment_count,
                COALESCE(SUM(p.amount), 0.0)    AS total_revenue
            FROM Sport sp
            LEFT JOIN Batch b      ON b.sport_id      = sp.sport_id
            LEFT JOIN Enrollment e ON e.batch_id      = b.batch_id
            LEFT JOIN Payment p    ON p.enrollment_id = e.enrollment_id
            GROUP BY sp.sport_id, sp.sport_name
            ORDER BY total_revenue DESC, sp.sport_name ASC;
        """
        return self.fetch_all(sql)

    def get_students_with_balance(self) -> list[sqlite3.Row]:
        """Return enrollments with Balance Due > 0 along with fee, paid, and balance."""
        sql = """
            SELECT
                st.student_id,
                st.student_name,
                b.batch_code,
                sp.sport_name,
                b.fee                                    AS batch_fee,
                COALESCE(SUM(p.amount), 0.0)             AS total_paid,
                (b.fee - COALESCE(SUM(p.amount), 0.0))   AS balance_due
            FROM Enrollment e
            INNER JOIN Student st ON st.student_id   = e.student_id
            INNER JOIN Batch b    ON b.batch_id      = e.batch_id
            INNER JOIN Sport sp   ON sp.sport_id     = b.sport_id
            LEFT JOIN Payment p   ON p.enrollment_id = e.enrollment_id
            WHERE e.status != 'Cancelled'
            GROUP BY e.enrollment_id, st.student_id, st.student_name, b.batch_code, sp.sport_name, b.fee
            HAVING (b.fee - COALESCE(SUM(p.amount), 0.0)) > 0
            ORDER BY balance_due DESC, st.student_name ASC;
        """
        return self.fetch_all(sql)

    def get_batch_occupancy(self) -> list[Batch]:
        """Return all batches as Batch objects populated with active enrollment counts."""
        sql = """
            SELECT
                b.batch_id,
                b.batch_code,
                b.sport_id,
                b.coach_id,
                sp.sport_name,
                c.coach_name,
                b.start_date,
                b.end_date,
                b.timing,
                b.capacity,
                b.fee,
                b.status,
                COUNT(CASE WHEN e.status = 'Active' THEN 1 END) AS enrolled_count
            FROM Batch b
            INNER JOIN Sport sp    ON sp.sport_id = b.sport_id
            INNER JOIN Coach c     ON c.coach_id  = b.coach_id
            LEFT JOIN Enrollment e ON e.batch_id  = b.batch_id
            GROUP BY b.batch_id, b.batch_code, b.sport_id, b.coach_id,
                     sp.sport_name, c.coach_name, b.start_date, b.end_date,
                     b.timing, b.capacity, b.fee, b.status
            ORDER BY b.batch_id ASC;
        """
        rows = self.fetch_all(sql)
        return [Batch.from_row(row) for row in rows]

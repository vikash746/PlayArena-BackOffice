-- =============================================================================
-- PlayArena Sports Academy - Back-Office Database Schema (SQLite)
-- Question 2 (Part B): DDL, Keys, Constraints, and Referential Integrity
-- =============================================================================
-- Execution note:
--   SQLite disables foreign key enforcement by default on every new connection.
--   Enable it explicitly before running DDL/DML statements.
-- =============================================================================

PRAGMA foreign_keys = ON;

-- Drop child tables before parent tables so the schema script can be re-run cleanly.
DROP TABLE IF EXISTS Payment;
DROP TABLE IF EXISTS Enrollment;
DROP TABLE IF EXISTS Student;
DROP TABLE IF EXISTS Batch;
DROP TABLE IF EXISTS Coach;
DROP TABLE IF EXISTS Sport;

-- -----------------------------------------------------------------------------
-- 1. Sport
--    Catalog of sports offered by the academy (1:N with Batch).
-- -----------------------------------------------------------------------------
CREATE TABLE Sport (
    sport_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    sport_name  TEXT    NOT NULL UNIQUE,
    category    TEXT    NOT NULL CHECK (category IN ('Indoor', 'Outdoor', 'Aquatic')),
    active      INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1))
);

-- -----------------------------------------------------------------------------
-- 2. Coach
--    Coaching staff assigned to batches (1:N with Batch).
--    Phone must be exactly 10 numeric digits; email must be unique.
-- -----------------------------------------------------------------------------
CREATE TABLE Coach (
    coach_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    coach_name     TEXT    NOT NULL,
    email          TEXT    NOT NULL UNIQUE,
    phone          TEXT    NOT NULL CHECK (
                       length(phone) = 10
                       AND phone GLOB '[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]'
                   ),
    specialisation TEXT    NOT NULL,
    hourly_rate    REAL    NOT NULL CHECK (hourly_rate > 0),
    joining_date   TEXT    NOT NULL CHECK (
                       joining_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
                       AND date(joining_date) IS NOT NULL
                   )
);

-- -----------------------------------------------------------------------------
-- 3. Batch
--    Scheduled coaching batch belonging to exactly one Sport and one Coach.
--    Relationships:
--      - Sport (1) ---> (N) Batch : ON DELETE RESTRICT prevents deleting a sport
--        that still has scheduled or historical batches.
--      - Coach (1) ---> (N) Batch : ON DELETE RESTRICT prevents deleting a coach
--        who is still assigned to a batch (reassign batches before removal).
--    Business rules enforced here:
--      - Capacity must be between 5 and 30 inclusive.
--      - Fee must be strictly greater than 0.
--      - End date must be strictly after start date.
--      - Status is restricted to 'Open', 'Full', or 'Closed' (default 'Open').
-- -----------------------------------------------------------------------------
CREATE TABLE Batch (
    batch_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_code  TEXT    NOT NULL UNIQUE,
    sport_id    INTEGER NOT NULL,
    coach_id    INTEGER NOT NULL,
    start_date  TEXT    NOT NULL CHECK (
                    start_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
                    AND date(start_date) IS NOT NULL
                ),
    end_date    TEXT    NOT NULL CHECK (
                    end_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
                    AND date(end_date) IS NOT NULL
                    AND end_date > start_date
                ),
    timing      TEXT    NOT NULL,
    capacity    INTEGER NOT NULL CHECK (capacity BETWEEN 5 AND 30),
    fee         REAL    NOT NULL CHECK (fee > 0),
    status      TEXT    NOT NULL DEFAULT 'Open' CHECK (status IN ('Open', 'Full', 'Closed')),
    FOREIGN KEY (sport_id) REFERENCES Sport(sport_id) ON DELETE RESTRICT,
    FOREIGN KEY (coach_id) REFERENCES Coach(coach_id) ON DELETE RESTRICT
);

-- -----------------------------------------------------------------------------
-- 4. Student
--    Registered academy students (1:N with Enrollment).
--    Constraints:
--      - Email is UNIQUE to prevent duplicate student profiles.
--      - Phone is required and must be exactly 10 digits.
--      - Emergency contact fields are optional for adults (18+) and required
--        by application rules for minors (<18); phone format is validated when set.
--      - Note: Minimum age (>= 5 years) cannot be placed in a SQLite CHECK
--        constraint because date('now') is non-deterministic; it is validated in
--        the application layer.
-- -----------------------------------------------------------------------------
CREATE TABLE Student (
    student_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name            TEXT    NOT NULL,
    date_of_birth           TEXT    NOT NULL CHECK (
                                date_of_birth GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
                                AND date(date_of_birth) IS NOT NULL
                            ),
    email                   TEXT    NOT NULL UNIQUE,
    phone                   TEXT    NOT NULL CHECK (
                                length(phone) = 10
                                AND phone GLOB '[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]'
                            ),
    city                    TEXT    NOT NULL,
    emergency_contact_name  TEXT,
    emergency_contact_phone TEXT    CHECK (
                                emergency_contact_phone IS NULL
                                OR (
                                    length(emergency_contact_phone) = 10
                                    AND emergency_contact_phone GLOB '[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]'
                                )
                            )
);

-- -----------------------------------------------------------------------------
-- 5. Enrollment
--    Junction table resolving the M:N relationship between Student and Batch.
--    Relationships:
--      - Student (1) ---> (N) Enrollment : ON DELETE CASCADE deletes a student's
--        enrollments when the student record is deleted.
--      - Batch (1)   ---> (N) Enrollment : ON DELETE CASCADE cleans up batch
--        enrollments if a test/cancelled batch is deleted.
--    Constraints:
--      - UNIQUE (student_id, batch_id) ensures a student can enroll in a given
--        batch only once.
--      - Status defaults to 'Active' and allows 'Active', 'Completed', 'Cancelled'.
-- -----------------------------------------------------------------------------
CREATE TABLE Enrollment (
    enrollment_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id      INTEGER NOT NULL,
    batch_id        INTEGER NOT NULL,
    enrollment_date TEXT    NOT NULL DEFAULT (date('now')) CHECK (
                        enrollment_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
                        AND date(enrollment_date) IS NOT NULL
                    ),
    status          TEXT    NOT NULL DEFAULT 'Active'
                        CHECK (status IN ('Active', 'Completed', 'Cancelled')),
    UNIQUE (student_id, batch_id),
    FOREIGN KEY (student_id) REFERENCES Student(student_id) ON DELETE CASCADE,
    FOREIGN KEY (batch_id)   REFERENCES Batch(batch_id)     ON DELETE CASCADE
);

-- -----------------------------------------------------------------------------
-- 6. Payment
--    Fee instalments linked to an Enrollment (1:N with Payment).
--    Relationships:
--      - Enrollment (1) ---> (N) Payment : ON DELETE CASCADE removes child
--        payment records whenever a parent enrollment is removed.
--    Constraints:
--      - Amount must be strictly greater than 0.
--      - Payment mode is restricted to 'Cash', 'UPI', or 'Card'.
-- -----------------------------------------------------------------------------
CREATE TABLE Payment (
    payment_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    enrollment_id INTEGER NOT NULL,
    amount        REAL    NOT NULL CHECK (amount > 0),
    payment_date  TEXT    NOT NULL DEFAULT (date('now')) CHECK (
                      payment_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
                      AND date(payment_date) IS NOT NULL
                  ),
    mode          TEXT    NOT NULL CHECK (mode IN ('Cash', 'UPI', 'Card')),
    FOREIGN KEY (enrollment_id) REFERENCES Enrollment(enrollment_id) ON DELETE CASCADE
);

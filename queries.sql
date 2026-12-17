-- =============================================================================
-- PlayArena Sports Academy - Assessment Queries (SQLite)
-- Question 2 (Part C): DML, DQL, Aggregate Functions, and Joins
-- =============================================================================

PRAGMA foreign_keys = ON;

-- -----------------------------------------------------------------------------
-- Query 1: Students enrolled in Cricket ordered by name (SELECT, WHERE, ORDER BY)
-- -----------------------------------------------------------------------------
SELECT
    st.student_id,
    st.student_name,
    st.email,
    st.phone,
    st.city,
    b.batch_code,
    e.status AS enrollment_status
FROM Student st
INNER JOIN Enrollment e ON e.student_id = st.student_id
INNER JOIN Batch b      ON b.batch_id   = e.batch_id
INNER JOIN Sport sp     ON sp.sport_id  = b.sport_id
WHERE sp.sport_name = 'Cricket'
  AND e.status != 'Cancelled'
ORDER BY st.student_name ASC;

-- -----------------------------------------------------------------------------
-- Query 2: DISTINCT list of student cities
-- -----------------------------------------------------------------------------
SELECT DISTINCT
    city
FROM Student
ORDER BY city ASC;

-- -----------------------------------------------------------------------------
-- Query 3: UPDATE - Close batches whose End Date is before today
-- -----------------------------------------------------------------------------
UPDATE Batch
SET status = 'Closed'
WHERE end_date < date('now')
  AND status != 'Closed';

-- -----------------------------------------------------------------------------
-- Query 4: DELETE - Remove Cancelled enrollments that have no payments
-- -----------------------------------------------------------------------------
DELETE FROM Enrollment
WHERE status = 'Cancelled'
  AND NOT EXISTS (
      SELECT 1
      FROM Payment p
      WHERE p.enrollment_id = Enrollment.enrollment_id
  );

-- -----------------------------------------------------------------------------
-- Query 5: Active student count per sport (COUNT, GROUP BY)
-- -----------------------------------------------------------------------------
SELECT
    sp.sport_name,
    COUNT(DISTINCT e.student_id) AS active_student_count
FROM Sport sp
LEFT JOIN Batch b       ON b.sport_id  = sp.sport_id
LEFT JOIN Enrollment e  ON e.batch_id  = b.batch_id
                       AND e.status    = 'Active'
GROUP BY sp.sport_id, sp.sport_name
ORDER BY active_student_count DESC, sp.sport_name ASC;

-- -----------------------------------------------------------------------------
-- Query 6: Total revenue per coach, only above 10,000 (SUM, GROUP BY, HAVING)
-- -----------------------------------------------------------------------------
SELECT
    c.coach_id,
    c.coach_name,
    c.specialisation,
    SUM(p.amount) AS total_revenue
FROM Coach c
INNER JOIN Batch b      ON b.coach_id      = c.coach_id
INNER JOIN Enrollment e ON e.batch_id      = b.batch_id
INNER JOIN Payment p    ON p.enrollment_id = e.enrollment_id
GROUP BY c.coach_id, c.coach_name, c.specialisation
HAVING SUM(p.amount) > 10000
ORDER BY total_revenue DESC;

-- -----------------------------------------------------------------------------
-- Query 7: Average, minimum, and maximum batch fee per sport (AVG, MIN, MAX)
-- -----------------------------------------------------------------------------
SELECT
    sp.sport_name,
    ROUND(AVG(b.fee), 2) AS avg_fee,
    MIN(b.fee)           AS min_fee,
    MAX(b.fee)           AS max_fee
FROM Sport sp
INNER JOIN Batch b ON b.sport_id = sp.sport_id
GROUP BY sp.sport_id, sp.sport_name
ORDER BY sp.sport_name ASC;

-- -----------------------------------------------------------------------------
-- Query 8: INNER JOIN showing student, sport, coach, and batch timing
--          for every active enrollment
-- -----------------------------------------------------------------------------
SELECT
    st.student_name,
    sp.sport_name,
    c.coach_name,
    b.batch_code,
    b.timing,
    e.enrollment_date
FROM Enrollment e
INNER JOIN Student st ON st.student_id = e.student_id
INNER JOIN Batch b    ON b.batch_id    = e.batch_id
INNER JOIN Sport sp   ON sp.sport_id   = b.sport_id
INNER JOIN Coach c    ON c.coach_id    = b.coach_id
WHERE e.status = 'Active'
ORDER BY sp.sport_name ASC, st.student_name ASC;

-- -----------------------------------------------------------------------------
-- Query 9: LEFT JOIN showing batches that have no enrollments yet
-- -----------------------------------------------------------------------------
SELECT
    b.batch_id,
    b.batch_code,
    sp.sport_name,
    c.coach_name,
    b.timing,
    b.capacity,
    b.fee,
    b.status
FROM Batch b
INNER JOIN Sport sp    ON sp.sport_id = b.sport_id
INNER JOIN Coach c     ON c.coach_id  = b.coach_id
LEFT JOIN Enrollment e ON e.batch_id  = b.batch_id
WHERE e.enrollment_id IS NULL
ORDER BY b.batch_id ASC;

-- -----------------------------------------------------------------------------
-- Query 10: Students with Balance Due > 0, showing fee, total paid, and balance
-- -----------------------------------------------------------------------------
SELECT
    st.student_id,
    st.student_name,
    b.batch_code,
    sp.sport_name,
    b.fee                                    AS batch_fee,
    COALESCE(SUM(p.amount), 0)               AS total_paid,
    (b.fee - COALESCE(SUM(p.amount), 0))     AS balance_due
FROM Enrollment e
INNER JOIN Student st ON st.student_id    = e.student_id
INNER JOIN Batch b    ON b.batch_id       = e.batch_id
INNER JOIN Sport sp   ON sp.sport_id      = b.sport_id
LEFT JOIN Payment p   ON p.enrollment_id  = e.enrollment_id
WHERE e.status != 'Cancelled'
GROUP BY e.enrollment_id, st.student_id, st.student_name, b.batch_code, sp.sport_name, b.fee
HAVING (b.fee - COALESCE(SUM(p.amount), 0)) > 0
ORDER BY balance_due DESC, st.student_name ASC;

# SQL Command Types Classification & DCL Reference

## 1. Classification of SQL Statements Used in PlayArena Back-Office

| Category | Full Name | Statements Used in Project | Purpose & File Location |
|---|---|---|---|
| **DDL** | Data Definition Language | `CREATE TABLE` (`Sport`, `Coach`, `Batch`, `Student`, `Enrollment`, `Payment`)<br>`DROP TABLE IF EXISTS` | Defines and resets database tables, primary keys, foreign keys, `UNIQUE`, `CHECK`, `NOT NULL`, and `DEFAULT` constraints (`schema.sql`). |
| **DML** | Data Manipulation Language | `INSERT INTO` (`Sport`, `Coach`, `Batch`, `Student`, `Enrollment`, `Payment`)<br>`UPDATE Batch SET status = ...`<br>`UPDATE Student SET phone = ...`<br>`DELETE FROM Enrollment ...`<br>`DELETE FROM Student ...` | Populates seed data (`seed.sql`), closes expired batches and cleans unpaid cancelled enrollments (`queries.sql`), and performs CRUD operations (`app/db.py`). |
| **DQL** | Data Query Language | `SELECT`, `SELECT DISTINCT`, `INNER JOIN`, `LEFT JOIN`, `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`, `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `COALESCE` | Queries enrolled students, distinct cities, coach revenue, fee statistics, unoccupied batches, balance due, and occupancy reports (`queries.sql`, `app/db.py`). |
| **TCL** | Transaction Control Language | `BEGIN TRANSACTION;` / `COMMIT;` (`seed.sql`)<br>`BEGIN IMMEDIATE;` / `conn.commit()` / `conn.rollback()` (`app/db.py`) | Ensures atomic multi-statement writes—for example, `Database.enroll_student()` inserts both `Enrollment` and the first `Payment` in one transaction, committing only if both succeed and rolling back if either fails. |
| **DCL** | Data Control Language | *Not supported natively in SQLite* (`GRANT`, `REVOKE` shown below for server RDBMS) | Controls user permissions and least-privilege access on multi-user database servers. |

> **Note on `PRAGMA foreign_keys = ON;`:** `PRAGMA` is a SQLite-specific configuration command (not standard ANSI DDL/DML) used at the start of `schema.sql`, `seed.sql`, `queries.sql`, and every connection in `app/db.py` so SQLite enforces foreign-key constraints and `ON DELETE RESTRICT` / `ON DELETE CASCADE` rules.

---

## 2. Actual Project Examples by Category

### DDL (`schema.sql`)
```sql
CREATE TABLE Batch (
    batch_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_code  TEXT    NOT NULL UNIQUE,
    sport_id    INTEGER NOT NULL,
    coach_id    INTEGER NOT NULL,
    capacity    INTEGER NOT NULL CHECK (capacity BETWEEN 5 AND 30),
    fee         REAL    NOT NULL CHECK (fee > 0),
    status      TEXT    NOT NULL DEFAULT 'Open' CHECK (status IN ('Open', 'Full', 'Closed')),
    FOREIGN KEY (sport_id) REFERENCES Sport(sport_id) ON DELETE RESTRICT,
    FOREIGN KEY (coach_id) REFERENCES Coach(coach_id) ON DELETE RESTRICT
);
```

### DML (`seed.sql`, `queries.sql`, `app/db.py`)
```sql
UPDATE Batch
SET status = 'Closed'
WHERE end_date < date('now')
  AND status != 'Closed';

DELETE FROM Enrollment
WHERE status = 'Cancelled'
  AND NOT EXISTS (
      SELECT 1
      FROM Payment p
      WHERE p.enrollment_id = Enrollment.enrollment_id
  );
```

### DQL (`queries.sql`, `app/db.py`)
```sql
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
```

### TCL (`app/db.py` – `Database.enroll_student()`)
```python
conn.execute("BEGIN IMMEDIATE;")
# 1. Insert Enrollment
# 2. Insert first Payment
# 3. Mark Batch 'Full' if capacity reached
conn.commit()    # runs only if all steps succeed
# On any error: conn.rollback()
```

---

## 3. DCL in a Server Database (`GRANT` & `REVOKE`)

### Why SQLite Does Not Have `GRANT` / `REVOKE`
SQLite is an **embedded, serverless, file-based** database engine. It has no user accounts, login authentication, or role-based privilege engine; access control is governed solely by operating-system file permissions on `playarena.db`.

### Illustrative Server RDBMS Statements (Read-Only Reports User)
If PlayArena Sports Academy migrated to a multi-user server database such as PostgreSQL or MySQL, a dedicated `reports_user` account used for dashboards and financial reporting should follow the **principle of least privilege** (read-only access, no write or schema-altering permissions):

```sql
-- Grant read-only SELECT access on reporting tables to the Reports user
GRANT SELECT ON Sport, Coach, Batch, Student, Enrollment, Payment
TO reports_user;

-- Ensure the Reports user cannot insert, update, or delete records
REVOKE INSERT, UPDATE, DELETE ON Student, Enrollment, Payment
FROM reports_user;

-- Example: revoke access to sensitive student contact details if restricted
REVOKE SELECT ON Student FROM reports_user;
```

### Explanation
- **`GRANT SELECT ... TO reports_user;`** allows the reporting account to run DQL queries (such as revenue by sport, balance due, and batch occupancy) without being able to modify rows or alter table definitions.
- **`REVOKE INSERT, UPDATE, DELETE ... FROM reports_user;`** explicitly removes data-modification privileges so a reporting script or compromised dashboard credential cannot tamper with enrollments, fees, or payment records.

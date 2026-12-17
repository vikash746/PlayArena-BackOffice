# Entity-Relationship (ER) Diagram

This ER diagram matches the exact tables, primary keys (`PK`), foreign keys (`FK`), unique constraints (`UK`), and cardinalities implemented in [schema.sql](../schema.sql).

```mermaid
erDiagram
    Sport {
        INTEGER sport_id PK
        TEXT sport_name UK
        TEXT category
        INTEGER active
    }

    Coach {
        INTEGER coach_id PK
        TEXT coach_name
        TEXT email UK
        TEXT phone
        TEXT specialisation
        REAL hourly_rate
        TEXT joining_date
    }

    Batch {
        INTEGER batch_id PK
        TEXT batch_code UK
        INTEGER sport_id FK
        INTEGER coach_id FK
        TEXT start_date
        TEXT end_date
        TEXT timing
        INTEGER capacity
        REAL fee
        TEXT status
    }

    Student {
        INTEGER student_id PK
        TEXT student_name
        TEXT date_of_birth
        TEXT email UK
        TEXT phone
        TEXT city
        TEXT emergency_contact_name
        TEXT emergency_contact_phone
    }

    Enrollment {
        INTEGER enrollment_id PK
        INTEGER student_id FK
        INTEGER batch_id FK
        TEXT enrollment_date
        TEXT status
    }

    Payment {
        INTEGER payment_id PK
        INTEGER enrollment_id FK
        REAL amount
        TEXT payment_date
        TEXT mode
    }

    Sport ||--o{ Batch : "offers (1:N, ON DELETE RESTRICT)"
    Coach ||--o{ Batch : "teaches (1:N, ON DELETE RESTRICT)"
    Student ||--o{ Enrollment : "registers in (1:N, ON DELETE CASCADE)"
    Batch ||--o{ Enrollment : "accepts (1:N, ON DELETE CASCADE)"
    Enrollment ||--o{ Payment : "collects (1:N, ON DELETE CASCADE)"
```

## Cardinality Summary
- **`Sport` → `Batch` (`1:N`):** Each sport offers zero or more batches; every batch belongs to exactly one sport.
- **`Coach` → `Batch` (`1:N`):** Each coach teaches zero or more batches; every batch is assigned to exactly one coach.
- **`Student` ↔ `Batch` (`M:N` resolved via `Enrollment`):**
  - **`Student` → `Enrollment` (`1:N`):** A student can hold multiple enrollments across batches.
  - **`Batch` → `Enrollment` (`1:N`):** A batch can have multiple student enrollments (`0` to `capacity`).
  - `UNIQUE (student_id, batch_id)` prevents duplicate enrollments in the same batch.
- **`Enrollment` → `Payment` (`1:N`):** An enrollment can have zero, one, or multiple instalment payments.

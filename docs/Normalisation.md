# Database Design & Normalisation (1NF → 2NF → 3NF)

## 1. Unnormalised Data (UNF)
Before normalisation, PlayArena Sports Academy tracked all entities inside a single flat spreadsheet similar to the sample below (aligned with the academy's Cricket, Swimming, and Tennis batches):

| Student | Student Phones | Sport | Coach | Coach Phone | Batch Timing | Fee | Payments |
|---|---|---|---|---|---|---|---|
| Arjun Kulkarni | 9840011111, 9840090001 (Emergency) | Cricket | Raghav Mohan | 9000012345 | Mon/Wed 6 AM | 6000 | 2000 (UPI, 2026-12-01); 2000 (Cash, 2026-12-10) |
| Arjun Kulkarni | 9840011111, 9840090001 (Emergency) | Swimming | Sneha Priya | 9000067890 | Sat/Sun 7 AM | 4500 | 4500 (Card, 2026-11-15) |
| Meera Subramanian | 9840033333 | Cricket | Raghav Mohan | 9000012345 | Mon/Wed 6 AM | 6000 | 6000 (UPI, 2026-12-01) |
| Kavin Rajan | 9840044444, 9840090002 (Emergency) | Tennis | Aravind Joseph | 9000011122 | Tue/Thu 5 PM | 7000 | 3500 (Card, 2026-12-10) |

### Problems in the Flat Sheet
- **Data redundancy:** Coach details (`Raghav Mohan`, `9000012345`) and student details repeat across rows.
- **Update anomalies:** Changing a coach's phone number requires editing multiple rows; missing one creates inconsistency.
- **Insertion anomalies:** A new batch (such as `BAT-0005`) cannot be recorded cleanly without a student, and a new student cannot be added without joining a batch.
- **Deletion anomalies:** Deleting a student's only enrollment row could erase batch, sport, and coach information.

---

## 2. First Normal Form (1NF)

### Rule Broken in UNF
**Repeating groups and non-atomic (multi-valued) cells:**
1. `Student Phones` stores multiple phone numbers in a single cell (student phone + emergency contact).
2. `Payments` packs multiple payment instalments (`amount`, `mode`, `payment_date`) into one semicolon-separated string.
3. There is no single unique primary key identifying each row cleanly.

### Resolution to 1NF
- Separate the student's primary `phone` from `emergency_contact_name` and `emergency_contact_phone` into atomic columns.
- Extract repeating `Payments` into their own child rows/table with atomic `amount`, `mode`, and `payment_date` columns.
- Assign explicit primary keys (`student_id`, `batch_id`, `enrollment_id`, `payment_id`).

**1NF Tables:**
- `StudentBatchEnrollment(enrollment_id [PK], student_id, student_name, date_of_birth, email, phone, city, emergency_contact_name, emergency_contact_phone, batch_id, batch_code, sport_id, sport_name, category, coach_id, coach_name, coach_email, coach_phone, specialisation, hourly_rate, joining_date, start_date, end_date, timing, capacity, fee, batch_status, enrollment_date, enrollment_status)`
- `Payment(payment_id [PK], enrollment_id [FK], amount, payment_date, mode)`

Every column now holds a single atomic value with no repeating groups.

---

## 3. Second Normal Form (2NF)

### Rule Broken in 1NF
**Partial functional dependencies:**
Even after removing repeating groups, a student-batch registration is logically identified by `(student_id, batch_id)` (with surrogate `enrollment_id`). However:
- Student attributes (`student_name`, `date_of_birth`, `email`, `phone`, `city`, `emergency_contact_name`, `emergency_contact_phone`) depend **only on `student_id`**, not on `batch_id`.
- Batch, sport, and coach attributes (`batch_code`, `timing`, `capacity`, `fee`, `sport_name`, `coach_name`, etc.) depend **only on `batch_id`**, not on `student_id`.

### Resolution to 2NF
Move attributes that depend only on part of the relationship into their own tables:
- **`Student(student_id [PK], student_name, date_of_birth, email, phone, city, emergency_contact_name, emergency_contact_phone)`**
- **`BatchDetails(batch_id [PK], batch_code, sport_id, sport_name, category, coach_id, coach_name, coach_email, coach_phone, specialisation, hourly_rate, joining_date, start_date, end_date, timing, capacity, fee, status)`**
- **`Enrollment(enrollment_id [PK], student_id [FK], batch_id [FK], enrollment_date, status)`** with `UNIQUE (student_id, batch_id)`
- **`Payment(payment_id [PK], enrollment_id [FK], amount, payment_date, mode)`**

Now every non-key attribute in every table depends on the **entire** primary key of its table.

---

## 4. Third Normal Form (3NF)

### Rule Broken in 2NF
**Transitive dependencies (non-key → non-key):**
Inside `BatchDetails`:
- `batch_id → sport_id → (sport_name, category, active)`
- `batch_id → coach_id → (coach_name, email, phone, specialisation, hourly_rate, joining_date)`

Sport attributes depend on `sport_id`, and Coach attributes depend on `coach_id`—neither depends directly on `batch_id`.

### Resolution to 3NF
Extract `Sport` and `Coach` into independent parent tables, leaving only foreign keys `sport_id` and `coach_id` in `Batch`.

---

## 5. Final 3NF Schema (6 Tables in `schema.sql`)

| Table | Primary Key | Foreign Keys | Key Constraints |
|---|---|---|---|
| **Sport** | `sport_id` | — | `sport_name UNIQUE`, `category IN ('Indoor', 'Outdoor', 'Aquatic')`, `active IN (0, 1)` |
| **Coach** | `coach_id` | — | `email UNIQUE`, `phone` (10 digits), `hourly_rate > 0`, ISO `joining_date` |
| **Batch** | `batch_id` | `sport_id → Sport(sport_id)` (`ON DELETE RESTRICT`)<br>`coach_id → Coach(coach_id)` (`ON DELETE RESTRICT`) | `batch_code UNIQUE`, `capacity BETWEEN 5 AND 30`, `fee > 0`, `end_date > start_date`, `status IN ('Open', 'Full', 'Closed')` |
| **Student** | `student_id` | — | `email UNIQUE`, `phone` (10 digits), optional 10-digit `emergency_contact_phone` |
| **Enrollment** | `enrollment_id` | `student_id → Student(student_id)` (`ON DELETE CASCADE`)<br>`batch_id → Batch(batch_id)` (`ON DELETE CASCADE`) | `UNIQUE (student_id, batch_id)`, `status DEFAULT 'Active' CHECK IN ('Active', 'Completed', 'Cancelled')` |
| **Payment** | `payment_id` | `enrollment_id → Enrollment(enrollment_id)` (`ON DELETE CASCADE`) | `amount > 0`, `mode IN ('Cash', 'UPI', 'Card')` |

### Resolving the Student–Batch Many-to-Many (`M:N`) Relationship
A **Student** can enroll in multiple **Batches** (e.g., Arjun Kulkarni is enrolled in `BAT-0001` Cricket and `BAT-0006` Swimming), and a **Batch** has many **Students** (e.g., `BAT-0001` has 5 enrolled students in `seed.sql`). Relational databases cannot model `M:N` directly with a single foreign key, so the relationship is decomposed into two `1:N` relationships through the **`Enrollment`** associative (junction) table:

$$\text{Student (1)} \longrightarrow \text{Enrollment (N)} \longleftarrow \text{Batch (1)}$$

- `Enrollment` stores `student_id`, `batch_id`, `enrollment_date`, `status`, and enforces `UNIQUE (student_id, batch_id)` so a student cannot join the same batch twice.
- This directly mirrors **`Enrollment__c`** in Question 1 (Salesforce), which acts as the junction object with Master-Detail relationships to `Student__c` and `Batch__c`.

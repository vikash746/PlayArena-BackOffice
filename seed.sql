-- =============================================================================
-- PlayArena Sports Academy - Seed Data (SQLite)
-- Question 2 (Part C): Realistic Fictional Dataset
-- =============================================================================

PRAGMA foreign_keys = ON;

BEGIN TRANSACTION;

-- -----------------------------------------------------------------------------
-- 1. Sports (5 sports)
-- -----------------------------------------------------------------------------
INSERT INTO Sport (sport_id, sport_name, category, active) VALUES
    (1, 'Cricket',   'Outdoor', 1),
    (2, 'Football',  'Outdoor', 1),
    (3, 'Badminton', 'Indoor',  1),
    (4, 'Swimming',  'Aquatic', 1),
    (5, 'Tennis',    'Outdoor', 1);

-- -----------------------------------------------------------------------------
-- 2. Coaches (5 coaches)
-- -----------------------------------------------------------------------------
INSERT INTO Coach (coach_id, coach_name, email, phone, specialisation, hourly_rate, joining_date) VALUES
    (1, 'Raghav Mohan',   'raghav.mohan@playarena.example',   '9000012345', 'Cricket',   1200.00, '2023-04-10'),
    (2, 'Sneha Priya',    'sneha.priya@playarena.example',    '9000067890', 'Swimming',  1100.00, '2023-07-15'),
    (3, 'Aravind Joseph', 'aravind.joseph@playarena.example', '9000011122', 'Tennis',    1050.00, '2024-01-08'),
    (4, 'Deepak Nair',    'deepak.nair@playarena.example',    '9000033344', 'Football',  1000.00, '2024-03-20'),
    (5, 'Kavitha Rao',    'kavitha.rao@playarena.example',    '9000055566', 'Badminton',  950.00, '2024-09-01');

-- -----------------------------------------------------------------------------
-- 3. Batches (8 batches)
--    - BAT-0002 has end_date < current date (2026-12-17) and status 'Open'
--      so Query 3 (UPDATE) can mark it 'Closed'.
--    - BAT-0005 intentionally has 0 enrollments for Query 9 (LEFT JOIN).
-- -----------------------------------------------------------------------------
INSERT INTO Batch (batch_id, batch_code, sport_id, coach_id, start_date, end_date, timing, capacity, fee, status) VALUES
    (1, 'BAT-0001', 1, 1, '2026-12-01', '2027-02-28', 'Mon/Wed 6 AM',     20, 6000.00, 'Open'),
    (2, 'BAT-0002', 1, 1, '2026-09-01', '2026-11-30', 'Tue/Thu 6 AM',     15, 5500.00, 'Open'),
    (3, 'BAT-0003', 2, 4, '2026-12-05', '2027-03-05', 'Mon/Wed/Fri 5 PM', 22, 5000.00, 'Open'),
    (4, 'BAT-0004', 3, 5, '2026-12-01', '2027-02-20', 'Tue/Thu 7 AM',     12, 4000.00, 'Open'),
    (5, 'BAT-0005', 3, 5, '2027-01-05', '2027-03-31', 'Sat/Sun 8 AM',     10, 4800.00, 'Open'),
    (6, 'BAT-0006', 4, 2, '2026-11-15', '2027-02-15', 'Sat/Sun 7 AM',     15, 4500.00, 'Open'),
    (7, 'BAT-0007', 5, 3, '2026-12-10', '2027-03-10', 'Tue/Thu 5 PM',     10, 7000.00, 'Open'),
    (8, 'BAT-0008', 2, 4, '2026-12-15', '2027-03-15', 'Sat/Sun 4 PM',     18, 6500.00, 'Open');

-- -----------------------------------------------------------------------------
-- 4. Students (18 students across 6 cities; minors include emergency contacts)
-- -----------------------------------------------------------------------------
INSERT INTO Student (student_id, student_name, date_of_birth, email, phone, city, emergency_contact_name, emergency_contact_phone) VALUES
    ( 1, 'Arjun Kulkarni',    '2012-05-14', 'arjun.kulkarni@student.example',    '9840011111', 'Chennai',    'Suresh Kulkarni',  '9840090001'),
    ( 2, 'Meera Subramanian', '2004-08-22', 'meera.subramanian@student.example', '9840033333', 'Chennai',    NULL,               NULL),
    ( 3, 'Kavin Rajan',       '2010-11-03', 'kavin.rajan@student.example',       '9840044444', 'Coimbatore', 'Rajan Velu',       '9840090002'),
    ( 4, 'Diya Menon',        '2015-03-19', 'diya.menon@student.example',        '9840055555', 'Kochi',      'Lakshmi Menon',    '9840090003'),
    ( 5, 'Rohan Deshmukh',    '2001-01-25', 'rohan.deshmukh@student.example',    '9840066666', 'Pune',       NULL,               NULL),
    ( 6, 'Ananya Reddy',      '2009-07-30', 'ananya.reddy@student.example',      '9840077777', 'Hyderabad',  'Prakash Reddy',    '9840090004'),
    ( 7, 'Vikram Shetty',     '1999-12-10', 'vikram.shetty@student.example',     '9840088888', 'Bengaluru',  NULL,               NULL),
    ( 8, 'Ishaan Verma',      '2014-09-05', 'ishaan.verma@student.example',      '9840111111', 'Bengaluru',  'Neha Verma',       '9840090005'),
    ( 9, 'Priya Krishnan',    '2003-04-12', 'priya.krishnan@student.example',    '9840122222', 'Chennai',    NULL,               NULL),
    (10, 'Siddharth Joshi',   '2011-06-18', 'siddharth.joshi@student.example',   '9840133333', 'Pune',       'Amit Joshi',       '9840090006'),
    (11, 'Tanvi Bhat',        '2016-02-28', 'tanvi.bhat@student.example',        '9840144444', 'Bengaluru',  'Ramesh Bhat',      '9840090007'),
    (12, 'Aditya Pillai',     '2000-10-09', 'aditya.pillai@student.example',     '9840155555', 'Kochi',      NULL,               NULL),
    (13, 'Nandini Iyer',      '2013-01-17', 'nandini.iyer@student.example',      '9840166666', 'Chennai',    'Ganesh Iyer',      '9840090008'),
    (14, 'Karthik Rao',       '2005-07-04', 'karthik.rao@student.example',       '9840177777', 'Hyderabad',  NULL,               NULL),
    (15, 'Snehal Patil',      '2002-11-21', 'snehal.patil@student.example',      '9840188888', 'Pune',       NULL,               NULL),
    (16, 'Aarav Sharma',      '2017-08-15', 'aarav.sharma@student.example',      '9840199999', 'Hyderabad',  'Pooja Sharma',     '9840090009'),
    (17, 'Ritika Sen',        '2006-03-08', 'ritika.sen@student.example',        '9840200001', 'Bengaluru',  NULL,               NULL),
    (18, 'Harshith Gowda',    '2011-12-01', 'harshith.gowda@student.example',    '9840200002', 'Coimbatore', 'Manjunath Gowda',  '9840090010');

-- -----------------------------------------------------------------------------
-- 5. Enrollments (24 enrollments: 18 Active, 3 Completed, 3 Cancelled)
--    - Enrollments 12 & 17 are Cancelled with 0 payments (removed by Query 4).
--    - Enrollment 18 is Cancelled with a partial payment (retained by Query 4).
-- -----------------------------------------------------------------------------
INSERT INTO Enrollment (enrollment_id, student_id, batch_id, enrollment_date, status) VALUES
    -- BAT-0001 (Cricket, fee 6000)
    ( 1,  1, 1, '2026-12-01', 'Active'),
    ( 2,  2, 1, '2026-12-01', 'Active'),
    ( 3,  5, 1, '2026-12-02', 'Active'),
    ( 4,  8, 1, '2026-12-03', 'Active'),
    ( 5, 14, 1, '2026-12-04', 'Active'),
    -- BAT-0002 (Cricket past batch, fee 5500)
    ( 6,  7, 2, '2026-09-01', 'Completed'),
    ( 7, 10, 2, '2026-09-02', 'Completed'),
    ( 8, 12, 2, '2026-09-03', 'Completed'),
    -- BAT-0003 (Football, fee 5000)
    ( 9,  3, 3, '2026-12-05', 'Active'),
    (10,  6, 3, '2026-12-05', 'Active'),
    (11, 11, 3, '2026-12-06', 'Active'),
    (12, 16, 3, '2026-12-06', 'Cancelled'),
    -- BAT-0008 (Football, fee 6500)
    (13, 15, 8, '2026-12-15', 'Active'),
    (14, 18, 8, '2026-12-15', 'Active'),
    -- BAT-0004 (Badminton, fee 4000)
    (15,  9, 4, '2026-12-01', 'Active'),
    (16, 13, 4, '2026-12-02', 'Active'),
    (17, 17, 4, '2026-12-03', 'Cancelled'),
    (18,  4, 4, '2026-12-04', 'Cancelled'),
    -- BAT-0006 (Swimming, fee 4500)
    (19,  1, 6, '2026-11-15', 'Active'),
    (20,  4, 6, '2026-11-16', 'Active'),
    (21, 13, 6, '2026-11-18', 'Active'),
    -- BAT-0007 (Tennis, fee 7000)
    (22,  3, 7, '2026-12-10', 'Active'),
    (23,  7, 7, '2026-12-10', 'Active'),
    (24,  9, 7, '2026-12-11', 'Active');

-- -----------------------------------------------------------------------------
-- 6. Payments (24 payments across Cash, UPI, Card)
--    Includes full payments, multi-instalment payments, partial payments,
--    and leaves Enrollment 5 unpaid so Balance Due > 0 covers 0-paid too.
-- -----------------------------------------------------------------------------
INSERT INTO Payment (payment_id, enrollment_id, amount, payment_date, mode) VALUES
    ( 1,  1, 2000.00, '2026-12-01', 'UPI'),
    ( 2,  1, 2000.00, '2026-12-10', 'Cash'),
    ( 3,  2, 6000.00, '2026-12-01', 'UPI'),
    ( 4,  3, 3500.00, '2026-12-02', 'Card'),
    ( 5,  4, 3000.00, '2026-12-03', 'UPI'),
    ( 6,  4, 3000.00, '2026-12-12', 'Card'),
    ( 7,  6, 5500.00, '2026-09-01', 'Card'),
    ( 8,  7, 5500.00, '2026-09-02', 'UPI'),
    ( 9,  8, 4000.00, '2026-09-03', 'Cash'),
    (10,  9, 5000.00, '2026-12-05', 'UPI'),
    (11, 10, 2500.00, '2026-12-05', 'Cash'),
    (12, 11, 5000.00, '2026-12-06', 'Card'),
    (13, 13, 6500.00, '2026-12-15', 'UPI'),
    (14, 14, 3000.00, '2026-12-15', 'Cash'),
    (15, 15, 4000.00, '2026-12-01', 'UPI'),
    (16, 16, 2000.00, '2026-12-02', 'Cash'),
    (17, 18, 1000.00, '2026-12-04', 'UPI'),
    (18, 19, 4500.00, '2026-11-15', 'Card'),
    (19, 20, 2000.00, '2026-11-16', 'Cash'),
    (20, 20, 2500.00, '2026-11-28', 'UPI'),
    (21, 21, 3000.00, '2026-11-18', 'UPI'),
    (22, 22, 3500.00, '2026-12-10', 'Card'),
    (23, 23, 7000.00, '2026-12-10', 'UPI'),
    (24, 24, 5000.00, '2026-12-11', 'Card');

COMMIT;

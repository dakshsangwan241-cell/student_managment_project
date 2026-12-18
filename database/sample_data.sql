USE student_management_app;

INSERT INTO students
    (student_code, first_name, last_name, email, phone, date_of_birth, gender, address, admission_date, status)
VALUES
    ('STU-2026-001', 'Aarav', 'Sharma', 'aarav@example.com', '+91-9000000001',
     '2005-04-12', 'Male', 'Pune', '2026-06-01', 'active'),
    ('STU-2026-002', 'Ananya', 'Patel', 'ananya@example.com', '+91-9000000002',
     '2005-09-23', 'Female', 'Mumbai', '2026-06-01', 'active');

INSERT INTO courses (course_code, name, department, credits, fee, description)
VALUES
    ('CS101', 'Introduction to Programming', 'Computer Science', 4, 12500.00,
     'Programming fundamentals and problem solving.'),
    ('DB201', 'Database Systems', 'Computer Science', 3, 11000.00,
     'Relational database design and SQL.');

INSERT INTO enrollments
    (student_id, course_id, academic_year, semester, enrolled_on, status)
SELECT s.id, c.id, '2026-2027', 'Semester 1', '2026-06-15', 'enrolled'
FROM students s
JOIN courses c ON c.course_code IN ('CS101', 'DB201')
WHERE s.student_code = 'STU-2026-001';
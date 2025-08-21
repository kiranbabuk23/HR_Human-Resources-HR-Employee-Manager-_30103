-- Create the departments table to categorize employees.
CREATE TABLE IF NOT EXISTS departments (
    id SERIAL PRIMARY KEY,
    department_name VARCHAR(255) NOT NULL UNIQUE
);

-- Create the employees table to store employee details.
-- It links to the departments table using a foreign key.
CREATE TABLE IF NOT EXISTS employees (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE,
    phone_number VARCHAR(20),
    job_title VARCHAR(255),
    start_date DATE NOT NULL,
    department_id INT REFERENCES departments(id),
    status VARCHAR(50) DEFAULT 'Active'
);

-- Create the performance_reviews table to log and track employee performance.
-- It links to the employees table.
CREATE TABLE IF NOT EXISTS performance_reviews (
    id SERIAL PRIMARY KEY,
    employee_id INT REFERENCES employees(id),
    review_date DATE NOT NULL,
    rating DECIMAL(3, 1),
    comments TEXT
);

-- Create the leave_requests table to manage employee leave.
-- It links to the employees table.
CREATE TABLE IF NOT EXISTS leave_requests (
    id SERIAL PRIMARY KEY,
    employee_id INT REFERENCES employees(id),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    reason TEXT,
    status VARCHAR(50) DEFAULT 'Pending'
);
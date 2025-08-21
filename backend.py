# backend_fin.py
import psycopg2
import streamlit as st

class DatabaseManager:
    """
    Manages all database operations for the HR Employee Manager.
    """
    def __init__(self, dbname, user, password, host, port):
        self.dbname = dbname
        self.user = user
        self.password = password
        self.host = host
        self.port = port
        self.conn = None

    def connect(self):
        """Establishes a connection to the PostgreSQL database."""
        try:
            self.conn = psycopg2.connect(
                dbname="DB4",
                user="postgres",
                password="Kiran2001##",
                host=self.host,
                port=self.port
            )
        except psycopg2.OperationalError as e:
            st.error(f"Error connecting to database: {e}")
            self.conn = None

    def close(self):
        """Closes the database connection."""
        if self.conn:
            self.conn.close()

    def setup_database(self):
        """
        Creates the necessary tables if they do not exist.
        Tables: departments, employees, performance_reviews, leave_requests.
        """
        if not self.conn:
            return

        with self.conn.cursor() as cur:
            # Create departments table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS departments (
                    id SERIAL PRIMARY KEY,
                    department_name VARCHAR(255) NOT NULL UNIQUE
                );
            """)

            # Create employees table for employee records
            cur.execute("""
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
            """)

            # Create performance_reviews table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS performance_reviews (
                    id SERIAL PRIMARY KEY,
                    employee_id INT REFERENCES employees(id),
                    review_date DATE NOT NULL,
                    rating DECIMAL(3, 1),
                    comments TEXT
                );
            """)

            # Create leave_requests table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS leave_requests (
                    id SERIAL PRIMARY KEY,
                    employee_id INT REFERENCES employees(id),
                    start_date DATE NOT NULL,
                    end_date DATE NOT NULL,
                    reason TEXT,
                    status VARCHAR(50) DEFAULT 'Pending'
                );
            """)
            self.conn.commit()

    # --- CRUD Operations for Departments ---
    def create_department(self, department_name):
        """Creates a new department."""
        try:
            with self.conn.cursor() as cur:
                cur.execute("INSERT INTO departments (department_name) VALUES (%s) RETURNING id;",
                            (department_name,))
                self.conn.commit()
                return cur.fetchone()[0]
        except psycopg2.IntegrityError:
            st.error("Error: A department with this name already exists.")
            return None

    def read_departments(self):
        """Reads all departments."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT * FROM departments ORDER BY department_name;")
            return cur.fetchall()

    # --- CRUD Operations for Employees ---
    def create_employee(self, name, email, phone, job_title, start_date, department_id):
        """Adds a new employee record."""
        try:
            with self.conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO employees (name, email, phone_number, job_title, start_date, department_id)
                    VALUES (%s, %s, %s, %s, %s, %s) RETURNING id;
                """, (name, email, phone, job_title, start_date, department_id))
                self.conn.commit()
                return cur.fetchone()[0]
        except psycopg2.IntegrityError:
            st.error("Error: An employee with this email already exists.")
            return None

    def read_employees(self):
        """Reads all employees with their department names."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.id, e.name, e.email, e.job_title, d.department_name, e.start_date, e.status
                FROM employees e
                LEFT JOIN departments d ON e.department_id = d.id
                ORDER BY e.name;
            """)
            return cur.fetchall()

    def get_employee_details(self, employee_id):
        """Reads a single employee's details."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT * FROM employees WHERE id = %s;", (employee_id,))
            return cur.fetchone()

    def update_employee(self, emp_id, name, email, phone, job_title, department_id):
        """Updates an existing employee record."""
        with self.conn.cursor() as cur:
            cur.execute("""
                UPDATE employees SET name = %s, email = %s, phone_number = %s, job_title = %s, department_id = %s
                WHERE id = %s;
            """, (name, email, phone, job_title, department_id, emp_id))
            self.conn.commit()

    def delete_employee(self, emp_id):
        """Deletes an employee record and associated data (reviews, leave)."""
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM performance_reviews WHERE employee_id = %s;", (emp_id,))
            cur.execute("DELETE FROM leave_requests WHERE employee_id = %s;", (emp_id,))
            cur.execute("DELETE FROM employees WHERE id = %s;", (emp_id,))
            self.conn.commit()

    # --- CRUD Operations for Performance Reviews ---
    def create_performance_review(self, employee_id, review_date, rating, comments):
        """Logs a new performance review."""
        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO performance_reviews (employee_id, review_date, rating, comments)
                VALUES (%s, %s, %s, %s);
            """, (employee_id, review_date, rating, comments))
            self.conn.commit()

    def read_performance_reviews(self, employee_id):
        """Reads all performance reviews for a specific employee."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT review_date, rating, comments
                FROM performance_reviews
                WHERE employee_id = %s
                ORDER BY review_date DESC;
            """, (employee_id,))
            return cur.fetchall()

    # --- CRUD Operations for Leave Requests ---
    def create_leave_request(self, employee_id, start_date, end_date, reason):
        """Creates a new leave request."""
        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO leave_requests (employee_id, start_date, end_date, reason)
                VALUES (%s, %s, %s, %s);
            """, (employee_id, start_date, end_date, reason))
            self.conn.commit()

    def read_leave_requests(self):
        """Reads all leave requests with employee names."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT lr.id, e.name, lr.start_date, lr.end_date, lr.reason, lr.status
                FROM leave_requests lr
                JOIN employees e ON lr.employee_id = e.id
                ORDER BY lr.start_date DESC;
            """)
            return cur.fetchall()
            
    def update_leave_status(self, leave_id, status):
        """Updates the status of a leave request."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE leave_requests SET status = %s WHERE id = %s;", (status, leave_id))
            self.conn.commit()

    # --- Business Insights Functions ---
    def get_employee_insights(self):
        """
        Provides business insights on the workforce.
        Returns total employees, breakdown by department, and average tenure.
        """
        with self.conn.cursor() as cur:
            # Total employee count
            cur.execute("SELECT COUNT(*) FROM employees;")
            total_employees = cur.fetchone()[0]

            # Employee breakdown by department
            cur.execute("""
                SELECT d.department_name, COUNT(e.id)
                FROM employees e
                JOIN departments d ON e.department_id = d.id
                GROUP BY d.department_name;
            """)
            department_breakdown = dict(cur.fetchall())
            
            # Average tenure
            cur.execute("SELECT AVG(CURRENT_DATE - start_date) FROM employees;")
            avg_tenure_days = cur.fetchone()[0]

        return {
            'total_employees': total_employees or 0,
            'department_breakdown': department_breakdown,
            'avg_tenure_days': avg_tenure_days or 0
        }
        
    def get_performance_insights(self):
        """
        Provides insights on employee performance.
        Returns overall average rating, min/max/avg ratings per department.
        """
        with self.conn.cursor() as cur:
            # Overall average rating
            cur.execute("SELECT AVG(rating) FROM performance_reviews;")
            overall_avg_rating = cur.fetchone()[0]
            
            # Average rating by department
            cur.execute("""
                SELECT d.department_name, AVG(pr.rating)
                FROM performance_reviews pr
                JOIN employees e ON pr.employee_id = e.id
                JOIN departments d ON e.department_id = d.id
                GROUP BY d.department_name;
            """)
            avg_rating_by_dept = dict(cur.fetchall())
            
            # Min/Max rating
            cur.execute("SELECT MIN(rating), MAX(rating) FROM performance_reviews;")
            min_max_rating = cur.fetchone()

        return {
            'overall_avg_rating': overall_avg_rating or 0,
            'avg_rating_by_dept': avg_rating_by_dept,
            'min_rating': min_max_rating[0] or 0,
            'max_rating': min_max_rating[1] or 0
        }
        
    def get_leave_insights(self):
        """
        Provides insights on leave requests.
        Returns total leave days taken and status counts.
        """
        with self.conn.cursor() as cur:
            # Total leave days
            cur.execute("SELECT SUM(end_date - start_date) FROM leave_requests WHERE status = 'Approved';")
            total_leave_days = cur.fetchone()[0]
            
            # Leave status breakdown
            cur.execute("SELECT status, COUNT(*) FROM leave_requests GROUP BY status;")
            leave_status_counts = dict(cur.fetchall())
            
        return {
            'total_leave_days': total_leave_days or 0,
            'leave_status_counts': leave_status_counts
        }
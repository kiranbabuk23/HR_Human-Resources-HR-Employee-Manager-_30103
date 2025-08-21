# frontend_fin.py
import streamlit as st
import pandas as pd
from backend import DatabaseManager
from datetime import date

# --- Configuration ---
DB_NAME = "DB4"
DB_USER = "postgres"  # Replace with your PostgreSQL username
DB_PASSWORD = "Kiran2001##"  # Replace with your PostgreSQL password
DB_HOST = "localhost"
DB_PORT = "5432"

db_manager = DatabaseManager(
    dbname="DB4",
    user="postgres",
    password="Kiran2001",
    host=DB_HOST,
    port=DB_PORT
)
db_manager.connect()
db_manager.setup_database()

# --- Streamlit UI Components ---
st.title("Human Resources (HR) Employee Manager 👩‍💼")
st.sidebar.header("Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "Employee Management", "Department & Roles", "Performance & Leave", "Business Insights"])

# --- Dashboard Section ---
if page == "Dashboard":
    st.header("HR Dashboard 📊")
    
    st.subheader("Employee Overview")
    employees = db_manager.read_employees()
    if employees:
        employees_df = pd.DataFrame(employees, columns=["ID", "Name", "Email", "Job Title", "Department", "Start Date", "Status"])
        st.dataframe(employees_df.set_index('ID'))
    else:
        st.info("No employees in the database. Add new employees on the 'Employee Management' page.")
        
    st.markdown("---")
    
    st.subheader("Upcoming Performance Reviews")
    # This feature would require a more complex query, but we can simulate it
    # Here's a placeholder to demonstrate the concept.
    st.info("No upcoming performance reviews scheduled.")
    
    st.markdown("---")
    
    st.subheader("Leave Requests Status")
    leave_requests = db_manager.read_leave_requests()
    if leave_requests:
        leave_df = pd.DataFrame(leave_requests, columns=["ID", "Employee", "Start Date", "End Date", "Reason", "Status"])
        st.dataframe(leave_df.set_index('ID'))
    else:
        st.info("No leave requests to display.")

# --- Employee Management Section ---
elif page == "Employee Management":
    st.header("Employee Records Management 👥")
    
    # Create Employee (C)
    st.subheader("Add New Employee")
    departments = db_manager.read_departments()
    if not departments:
        st.warning("Please create at least one department first on the 'Department & Roles' page.")
    else:
        dept_options = {d[1]: d[0] for d in departments}
        
        with st.form("add_employee_form"):
            name = st.text_input("Name")
            email = st.text_input("Email")
            phone = st.text_input("Phone Number")
            job_title = st.text_input("Job Title")
            start_date = st.date_input("Start Date", value=date.today())
            department_name = st.selectbox("Department", list(dept_options.keys()))
            submitted = st.form_submit_button("Add Employee")
            if submitted:
                if name and email and department_name:
                    dept_id = dept_options[department_name]
                    employee_id = db_manager.create_employee(name, email, phone, job_title, start_date, dept_id)
                    if employee_id:
                        st.success(f"Employee '{name}' added successfully!")
                else:
                    st.error("Name, Email, and Department are required.")

    st.markdown("---")
    
    # Read, Update, Delete Employee (R, U, D)
    st.subheader("Manage Existing Employees")
    employees = db_manager.read_employees()
    if employees:
        employees_df = pd.DataFrame(employees, columns=["ID", "Name", "Email", "Job Title", "Department", "Start Date", "Status"])
        selected_employee_name = st.selectbox("Select an employee", employees_df['Name'])
        
        if selected_employee_name:
            selected_employee_id = employees_df[employees_df['Name'] == selected_employee_name]['ID'].iloc[0]
            employee_details = db_manager.get_employee_details(selected_employee_id)

            # Update Employee Form
            with st.form("update_employee_form"):
                st.write(f"Update details for **{selected_employee_name}**")
                new_name = st.text_input("Name", value=employee_details[1])
                new_email = st.text_input("Email", value=employee_details[2])
                new_phone = st.text_input("Phone Number", value=employee_details[3])
                new_job_title = st.text_input("Job Title", value=employee_details[4])
                
                # Department update
                current_dept_id = employee_details[6]
                current_dept_name = next(d[1] for d in departments if d[0] == current_dept_id) if current_dept_id else None
                new_dept_name = st.selectbox("Department", list(dept_options.keys()), index=list(dept_options.keys()).index(current_dept_name) if current_dept_name else 0)
                new_dept_id = dept_options[new_dept_name]

                update_button = st.form_submit_button("Update Employee")
                if update_button:
                    db_manager.update_employee(selected_employee_id, new_name, new_email, new_phone, new_job_title, new_dept_id)
                    st.success("Employee information updated successfully!")
            
            # Delete Employee Button
            if st.button(f"Delete '{selected_employee_name}'", key=f"delete_emp_{selected_employee_id}"):
                db_manager.delete_employee(selected_employee_id)
                st.success("Employee record deleted.")
                st.rerun()
    else:
        st.info("No employees to manage.")

# --- Department & Roles Section ---
elif page == "Department & Roles":
    st.header("Department and Role Management 🏢")
    
    # Create Department (C)
    st.subheader("Add New Department")
    with st.form("add_department_form"):
        department_name = st.text_input("Department Name")
        submitted = st.form_submit_button("Add Department")
        if submitted:
            if department_name:
                db_manager.create_department(department_name)
                st.success(f"Department '{department_name}' added.")
            else:
                st.error("Department name is required.")

    st.markdown("---")
    
    # Read Departments (R)
    st.subheader("Current Departments")
    departments = db_manager.read_departments()
    if departments:
        departments_df = pd.DataFrame(departments, columns=["ID", "Department Name"])
        st.dataframe(departments_df.set_index('ID'))
    else:
        st.info("No departments created yet.")

# --- Performance & Leave Section ---
elif page == "Performance & Leave":
    st.header("Performance and Leave Tracking 📝")
    
    # Log Performance Review (C)
    st.subheader("Log Performance Review")
    employees = db_manager.read_employees()
    if not employees:
        st.warning("Please add employees first to log a review.")
    else:
        employee_options = {e[1]: e[0] for e in employees}
        with st.form("add_review_form"):
            selected_employee_name = st.selectbox("Select Employee", list(employee_options.keys()))
            review_date = st.date_input("Review Date", value=date.today())
            rating = st.number_input("Rating (1.0 - 5.0)", min_value=1.0, max_value=5.0, step=0.1)
            comments = st.text_area("Comments")
            review_button = st.form_submit_button("Log Review")
            if review_button:
                selected_employee_id = employee_options[selected_employee_name]
                db_manager.create_performance_review(selected_employee_id, review_date, rating, comments)
                st.success("Performance review logged successfully!")
    
    st.markdown("---")
    
    # Track Leave (C, U, R)
    st.subheader("Manage Leave Requests")
    with st.form("add_leave_form"):
        st.write("### New Leave Request")
        employee_options = {e[1]: e[0] for e in db_manager.read_employees()}
        selected_employee_name = st.selectbox("Select Employee", list(employee_options.keys()), key='leave_emp_select')
        start_date = st.date_input("Start Date", value=date.today(), key='start_date')
        end_date = st.date_input("End Date", value=date.today(), key='end_date')
        reason = st.text_area("Reason for Leave", key='reason')
        leave_button = st.form_submit_button("Submit Leave Request")
        if leave_button:
            selected_employee_id = employee_options[selected_employee_name]
            db_manager.create_leave_request(selected_employee_id, start_date, end_date, reason)
            st.success("Leave request submitted.")

    st.markdown("---")
    st.subheader("Leave Requests Status")
    leave_requests = db_manager.read_leave_requests()
    if leave_requests:
        leave_df = pd.DataFrame(leave_requests, columns=["ID", "Employee", "Start Date", "End Date", "Reason", "Status"])
        st.dataframe(leave_df.set_index('ID'))
        
        st.subheader("Update Leave Status")
        leave_ids = leave_df['ID'].tolist()
        selected_leave_id = st.selectbox("Select Leave Request ID", leave_ids)
        if selected_leave_id:
            current_status = leave_df[leave_df['ID'] == selected_leave_id]['Status'].iloc[0]
            new_status = st.selectbox("New Status", ["Pending", "Approved", "Denied"], index=["Pending", "Approved", "Denied"].index(current_status))
            if st.button("Update Status", key=f"update_leave_{selected_leave_id}"):
                db_manager.update_leave_status(selected_leave_id, new_status)
                st.success("Leave status updated.")
                st.rerun()
    else:
        st.info("No leave requests to manage.")

# --- Business Insights Section ---
elif page == "Business Insights":
    st.header("HR Business Insights 📈")
    
    st.subheader("Workforce Analytics")
    employee_insights = db_manager.get_employee_insights()
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="Total Employees", value=employee_insights['total_employees'])
    with col2:
        avg_tenure_years = round(employee_insights['avg_tenure_days'] / 365, 2)
        st.metric(label="Average Employee Tenure", value=f"{avg_tenure_years} years")

    st.write("---")
    st.subheader("Employee Breakdown by Department")
    dept_df = pd.DataFrame(employee_insights['department_breakdown'].items(), columns=["Department", "Employee Count"])
    if not dept_df.empty:
        st.bar_chart(dept_df.set_index('Department'))
    else:
        st.info("No departmental data available.")
        
    st.markdown("---")
    
    st.subheader("Performance Review Insights")
    performance_insights = db_manager.get_performance_insights()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Overall Avg. Rating", value=f"{performance_insights['overall_avg_rating']:.2f}")
    with col2:
        st.metric(label="Highest Rating", value=performance_insights['max_rating'])
    with col3:
        st.metric(label="Lowest Rating", value=performance_insights['min_rating'])
        
    st.write("---")
    st.subheader("Average Rating by Department")
    if performance_insights['avg_rating_by_dept']:
        avg_rating_df = pd.DataFrame(performance_insights['avg_rating_by_dept'].items(), columns=["Department", "Avg. Rating"])
        st.bar_chart(avg_rating_df.set_index('Department'))
    else:
        st.info("No performance review data available.")
        
    st.markdown("---")
    
    st.subheader("Leave and Absence Insights")
    leave_insights = db_manager.get_leave_insights()
    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="Total Approved Leave Days", value=leave_insights['total_leave_days'])
    with col2:
        st.metric(label="Total Leave Requests", value=sum(leave_insights['leave_status_counts'].values()))
        
    st.write("---")
    st.subheader("Leave Request Status Breakdown")
    leave_status_df = pd.DataFrame(leave_insights['leave_status_counts'].items(), columns=["Status", "Count"])
    st.bar_chart(leave_status_df.set_index('Status'))
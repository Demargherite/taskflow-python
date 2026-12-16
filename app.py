
# ==========================================
# TASKFLOW - TASK MANAGEMENT SYSTEM
# Developed using Python, Flask and Supabase
# ==========================================

# Import os to access environment variables
import os

# Import load_dotenv to load variables from the .env file
from dotenv import load_dotenv

# Load environment variables before connecting to Supabase
load_dotenv()


# Import Flask and its required functions
from flask import (
    Flask,           # Creates the Flask web application
    render_template, # Displays HTML templates
    request,         # Retrieves data submitted by users
    redirect,        # Redirects users to another URL
    url_for,         # Generates URLs based on Flask route names
    flash            # Displays temporary notification messages
)

# Import the Supabase database connection from config.py
from config import supabase


# ==========================================
# FLASK APPLICATION CONFIGURATION
# ==========================================

# Creates the Flask application instance
app = Flask(__name__)

# Gets the Flask secret key from the .env file
# This key secures Flask sessions and flash messages
app.secret_key = os.getenv("FLASK_SECRET_KEY")

# Checks whether the Flask secret key exists
if not app.secret_key:
    raise ValueError(
        "FLASK_SECRET_KEY is missing. "
        "Please add it to your .env file."
    )


# ==========================================
# 1. HOME PAGE - READ TASKS
# ==========================================

# Defines the home page URL route.
# When users visit "/", Flask executes the index() function.
@app.route("/")
def index():

    # Connects to the Supabase tasks table.
    # Retrieves all task records and sorts them by creation date.
    # Newest tasks will appear first.
    response = (
        supabase
        .table("tasks")                    # Specifies the tasks database table
        .select("*")                       # Retrieves all columns and records
        .order("created_at", desc=True)    # Sorts records in descending order
        .execute()                         # Executes the database query
    )

    # Stores the retrieved task records in a Python variable.
    # Returns an empty list if there are no records.
    tasks = response.data or []


    # ----------------------------------
    # DASHBOARD STATISTICS
    # ----------------------------------

    # Counts the total number of tasks.
    total_tasks = len(tasks)

    # Counts tasks with Pending status.
    pending_tasks = sum(
        1 for task in tasks
        if task["status"] == "Pending"
    )

    # Counts tasks with In Progress status.
    in_progress_tasks = sum(
        1 for task in tasks
        if task["status"] == "In Progress"
    )

    # Counts tasks with Completed status.
    completed_tasks = sum(
        1 for task in tasks
        if task["status"] == "Completed"
    )


    # Sends the task records and dashboard statistics
    # to index.html so they can be displayed on the webpage.
    return render_template(
        "index.html",
        tasks=tasks,
        total_tasks=total_tasks,
        pending_tasks=pending_tasks,
        in_progress_tasks=in_progress_tasks,
        completed_tasks=completed_tasks
    )


# ==========================================
# 2. CREATE TASK
# ==========================================

# Defines the /add URL route.
# GET displays the form, while POST processes submitted task information.
@app.route("/add", methods=["GET", "POST"])
def add_task():

    # Checks whether the user submitted the form using POST.
    if request.method == "POST":

        # Retrieves task information submitted through the HTML form.
        # strip() removes unnecessary spaces from the beginning and end.
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        priority = request.form.get("priority", "Medium")
        status = request.form.get("status", "Pending")
        due_date = request.form.get("due_date") or None


        # ----------------------------------
        # INPUT VALIDATION
        # ----------------------------------

        # Checks whether the task title is empty.
        if not title:
            flash("Task title is required.", "danger")

            # Redirects the user back to the Add Task page.
            return redirect(url_for("add_task"))

        # Checks whether the selected priority is valid.
        if priority not in ["Low", "Medium", "High"]:
            flash("Invalid priority.", "danger")
            return redirect(url_for("add_task"))

        # Checks whether the selected status is valid.
        if status not in ["Pending", "In Progress", "Completed"]:
            flash("Invalid status.", "danger")
            return redirect(url_for("add_task"))


        # ----------------------------------
        # PREPARE TASK DATA
        # ----------------------------------

        # Organizes the submitted information into a Python dictionary.
        # The dictionary will be inserted into the Supabase database.
        task_data = {
            "title": title,
            "description": description,
            "priority": priority,
            "status": status,
            "due_date": due_date
        }


        # ----------------------------------
        # INSERT TASK INTO DATABASE
        # ----------------------------------

        # Inserts a new task record into the Supabase tasks table.
        # execute() runs the database insertion operation.
        supabase.table("tasks").insert(task_data).execute()

        # Displays a success notification after the task is created.
        flash("Task successfully created!", "success")

        # Redirects the user to the dashboard after creating the task.
        return redirect(url_for("index"))


    # If the request method is GET, display the add_task.html form.
    return render_template("add_task.html")


# ==========================================
# 3. UPDATE TASK
# ==========================================

# Defines the edit route.
# <int:task_id> captures the task ID from the URL as an integer.
@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):

    # Retrieves the task record that matches the specified task ID.
    response = (
        supabase
        .table("tasks")        # Specifies the tasks table
        .select("*")           # Retrieves the task information
        .eq("id", task_id)     # Finds the record with the matching ID
        .execute()             # Executes the database query
    )


    # Checks whether the requested task exists.
    if not response.data:

        # Displays an error notification if the task cannot be found.
        flash("Task not found.", "danger")

        # Redirects the user to the dashboard.
        return redirect(url_for("index"))


    # Stores the retrieved task information in a variable.
    task = response.data[0]


    # Checks whether the user submitted the edit form.
    if request.method == "POST":

        # Retrieves the updated information from the HTML form.
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        priority = request.form.get("priority", "Medium")
        status = request.form.get("status", "Pending")
        due_date = request.form.get("due_date") or None


        # ----------------------------------
        # INPUT VALIDATION
        # ----------------------------------

        # Checks whether the updated task title is empty.
        if not title:
            flash("Task title is required.", "danger")
            return redirect(url_for("edit_task", task_id=task_id))

        # Validates the updated priority value.
        if priority not in ["Low", "Medium", "High"]:
            flash("Invalid priority.", "danger")
            return redirect(url_for("edit_task", task_id=task_id))

        # Validates the updated status value.
        if status not in ["Pending", "In Progress", "Completed"]:
            flash("Invalid status.", "danger")
            return redirect(url_for("edit_task", task_id=task_id))


        # ----------------------------------
        # PREPARE UPDATED TASK DATA
        # ----------------------------------

        # Stores the updated task information in a dictionary.
        updated_data = {
            "title": title,
            "description": description,
            "priority": priority,
            "status": status,
            "due_date": due_date
        }


        # ----------------------------------
        # UPDATE DATABASE RECORD
        # ----------------------------------

        # Updates the existing task record in Supabase.
        # .eq() ensures that only the task with the matching ID is updated.
        (
            supabase
            .table("tasks")
            .update(updated_data)
            .eq("id", task_id)
            .execute()
        )

        # Displays a success notification after updating the task.
        flash("Task successfully updated!", "success")

        # Redirects the user to the dashboard.
        return redirect(url_for("index"))


    # If the request method is GET, display the edit form.
    # Passes the existing task information to edit_task.html.
    return render_template(
        "edit_task.html",
        task=task
    )


# ==========================================
# 4. DELETE TASK
# ==========================================

# Defines the delete route.
# The task ID identifies which record should be deleted.
# POST is used to prevent deletion through a simple GET request.
@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):

    # Deletes the task record from Supabase.
    # .eq() identifies the record using its task ID.
    (
        supabase
        .table("tasks")
        .delete()
        .eq("id", task_id)
        .execute()
    )

    # Displays a success notification after deletion.
    flash("Task successfully deleted!", "success")

    # Redirects the user back to the dashboard.
    return redirect(url_for("index"))


# ==========================================
# 5. HEALTH CHECK
# ==========================================

# Defines a health-check endpoint.
# This endpoint allows us to check whether the Flask application is running.
@app.route("/health")
def health():

    # Returns a JSON response indicating that the application is healthy.
    return {"status": "healthy"}, 200


# ==========================================
# 6. RUN FLASK APPLICATION
# ==========================================

# Checks whether this Python file is being executed directly.
# If true, starts the Flask development server.
if __name__ == "__main__":

    # Reads the debug setting from environment variables.
    # Debug mode should be disabled in production.
    debug_mode = os.getenv(
        "FLASK_DEBUG", "False"
    ).lower() == "true"

    # Starts the Flask development server.
    app.run(debug=debug_mode)

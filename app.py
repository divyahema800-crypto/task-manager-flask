# Import required libraries
from flask import Flask, request, jsonify
from asgiref.wsgi import WsgiToAsgi
import sqlite3
import os

# Create a Flask app
app = Flask(__name__)

# Convert Flask app to ASGI app
asgi_app = WsgiToAsgi(app)

# Database file (SQLite)
DB_FILE = "tasks.db"

# Function to initialize the database and create tables if they don't exist
def init_db():
    if not os.path.exists(DB_FILE):  # Check if the DB file exists
        conn = sqlite3.connect(DB_FILE)  # Create/connect to the DB
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,  # Auto-increment ID
            title TEXT NOT NULL,  # Task title
            done BOOLEAN NOT NULL DEFAULT 0  # Whether the task is completed (default: false)
        )
        """)
        conn.commit()  # Save changes
        conn.close()   # Close the connection

# Run database initialization when the app starts
init_db()

# Home route
@app.route("/")  # When you visit the root URL (http://127.0.0.1:5000/)
def home():
    return "Task Manager Home"  # Simple message when accessing home

# Route to add a task (POST)
@app.route("/tasks", methods=["POST"])  # Accepts POST requests at /tasks
def add_task():
    data = request.json  # Get JSON data sent in the request
    if "title" not in data:  # Ensure a title is provided
        return jsonify({"error": "Title is required"}), 400  # Return an error if no title

    # Insert the new task into the database
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO tasks (title) VALUES (?)", (data['title'],))
    conn.commit()  # Save the new task
    conn.close()
    return jsonify({"message": "Task added"}), 201  # Success message

# Route to list all tasks (GET)
@app.route("/tasks", methods=["GET"])  # Accepts GET requests at /tasks
def list_tasks():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, done FROM tasks")  # Get all tasks from the DB
    tasks = [{"id": row[0], "title": row[1], "done": bool(row[2])} for row in cursor.fetchall()]
    conn.close()
    return jsonify(tasks)  # Return tasks in JSON format

# Route to mark a task as done (PUT)
@app.route("/tasks/<int:task_id>", methods=["PUT"])  # Accepts PUT requests at /tasks/<task_id>
def mark_done(task_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks SET done = 1 WHERE id = ?", (task_id,))  # Mark the task as done
    conn.commit()
    conn.close()
    return jsonify({"message": f"Task {task_id} marked as done"})  # Success message

# Route to delete a task (DELETE)
@app.route("/tasks/<int:task_id>", methods=["DELETE"])  # Accepts DELETE requests at /tasks/<task_id>
def delete_task(task_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))  # Delete the task from the DB
    conn.commit()
    conn.close()
    return jsonify({"message": f"Task {task_id} deleted"})  # Success message

# Run the Flask app using Uvicorn
if __name__ == "__main__":
    app.run(debug=True, port=5000)
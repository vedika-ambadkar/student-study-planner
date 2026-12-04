
from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import date, timedelta

app = Flask(__name__)

FILE = "tasks.json"


# Load saved tasks
def load_tasks():
    if os.path.exists(FILE):
        try:
            with open(FILE, "r", encoding="utf-8") as f:
                tasks = json.load(f)

            if not isinstance(tasks, list):
                return []

            # Support tasks created in the old version
            for task in tasks:
                task.setdefault("subject", "General")
                task.setdefault("date", date.today().isoformat())
                task.setdefault("hours", 1)
                task.setdefault("priority", "Medium")
                task.setdefault("completed", False)

            return tasks

        except (json.JSONDecodeError, OSError):
            return []

    return []


# Save tasks
def save_tasks(tasks):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=4)


# Dashboard
@app.route("/")
def home():
    tasks = load_tasks()

    total = len(tasks)
    completed = sum(1 for t in tasks if t["completed"])
    pending = total - completed

    study_hours = sum(float(t.get("hours", 0)) for t in tasks)

    progress = round((completed / total) * 100) if total else 0

    subjects = sorted(set(t["subject"] for t in tasks))

    # Weekly calendar
    today = date.today()
    monday = today - timedelta(days=today.weekday())

    week_days = []

    for i in range(7):
        current = monday + timedelta(days=i)

        day_tasks = [
            t for t in tasks
            if t.get("date") == current.isoformat()
        ]

        week_days.append({
            "name": current.strftime("%a"),
            "number": current.day,
            "date": current.isoformat(),
            "count": len(day_tasks),
            "is_today": current == today
        })

    return render_template(
        "index.html",
        tasks=tasks,
        total=total,
        completed=completed,
        pending=pending,
        study_hours=round(study_hours, 1),
        progress=progress,
        subjects=subjects,
        week_days=week_days,
        today=today.isoformat()
    )


# Add task
@app.route("/add", methods=["POST"])
def add_task():
    name = request.form.get("task", "").strip()
    subject = request.form.get("subject", "General").strip()
    task_date = request.form.get("study_date", date.today().isoformat())
    priority = request.form.get("priority", "Medium")

    try:
        hours = float(request.form.get("hours", 1))
    except ValueError:
        hours = 1

    if name:
        tasks = load_tasks()

        tasks.append({
            "name": name,
            "subject": subject or "General",
            "date": task_date,
            "hours": max(0, hours),
            "priority": priority,
            "completed": False
        })

        save_tasks(tasks)

    return redirect(url_for("home") + "#topics")


# Complete task
@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    tasks = load_tasks()

    if 0 <= task_id < len(tasks):
        tasks[task_id]["completed"] = True
        save_tasks(tasks)

    return redirect(url_for("home") + "#topics")


# Delete task
@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    tasks = load_tasks()

    if 0 <= task_id < len(tasks):
        tasks.pop(task_id)
        save_tasks(tasks)

    return redirect(url_for("home") + "#topics")


if __name__ == "__main__":
    app.run(debug=True)

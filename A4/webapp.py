from flask import Flask, render_template, request, redirect, url_for, session
import csv
from pathlib import Path
import pandas as pd
from datetime import date
from functools import wraps

app = Flask(__name__)

# Needed for sessions (change this to something secret / random)
app.secret_key = "change_this_to_something_secret"

# -----------------------------
# CONFIG & DATA STRUCTURES
# -----------------------------

DATA_FILE = Path("data") / "logs.csv"
DATA_FILE.parent.mkdir(exist_ok=True)  # make sure /data exists

# Fake "user database" for login demo
# NOTE: New signups are stored in this dict in memory.
# They will reset when you restart the app (fine for a class project).
USERS = {
    "test@test.com": {
        "password": "meeps",
        "name": "Test User"
    }
}

# Dictionary using lists & nested dicts
CHALLENGES = {
    "hard": {
        "name": "75 Hard",
        "days": 75,
        "description": "Very intense challenge focused on discipline, strict habits, and no compromises.",
        "tasks": [
            "Two 45-minute workouts (one must be outside)",
            "Drink 1 gallon of water",
            "Read 10 pages of a non-fiction book",
            "Follow a strict diet (no cheat meals)",
            "Take a daily progress photo"
        ]
    },
    "medium": {
        "name": "75 Medium",
        "days": 45,
        "description": "Balanced challenge that builds habits with a moderate level of difficulty.",
        "tasks": [
            "One 45–60 minute workout",
            "Drink 80 oz of water",
            "Read 5–10 pages",
            "Follow mostly clean eating (few treats allowed)"
        ]
    },
    "soft": {
        "name": "75 Soft",
        "days": 30,
        "description": "Gentle habit-building challenge focused on consistency and mindset.",
        "tasks": [
            "20–30 minutes of movement",
            "Drink at least 60 oz of water",
            "Read or journal for 10 minutes",
            "Aim for generally balanced meals"
        ]
    }
}

# columns we'll store in the CSV file
FIELDNAMES = [
    "user_email",
    "date",
    "challenge_key",
    "did_workout",
    "drank_water",
    "did_reading",
    "followed_diet",
    "all_tasks_done"
]


# -----------------------------
# AUTH / LOGIN HELPERS
# -----------------------------

def login_required(view_func):
    """
    Decorator that redirects to /login if the user is not logged in.
    Uses session['user_email'] to check login state.
    """
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "user_email" not in session:
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
    return wrapped_view


# -----------------------------
# HELPER FUNCTIONS
# -----------------------------

def calculate_quiz_score(form) -> int:
    """
    Sum up the values from q1–q8.
    Each answer is 1 (soft), 2 (medium), or 3 (hard).
    """
    total = 0
    for i in range(1, 9):
        value = form.get(f"q{i}")
        try:
            total += int(value)
        except (TypeError, ValueError):
            # If something is missing or invalid, just ignore it
            continue
    return total


def recommend_challenge(score: int) -> str:
    """
    Decide which challenge based on total quiz score.
    20–24: hard
    14–19: medium
    8–13: soft
    """
    if score >= 20:
        return "hard"
    elif score >= 14:
        return "medium"
    else:
        return "soft"


def init_csv_if_needed():
    """
    Create the CSV with a header row if it doesn't exist yet.
    Uses file I/O with csv module.
    """
    if not DATA_FILE.exists():
        with DATA_FILE.open(mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()


def save_log_row(row_dict: dict):
    """
    Append a row of daily log data to the CSV file.
    """
    init_csv_if_needed()
    with DATA_FILE.open(mode="a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writerow(row_dict)


def load_logs_df():
    """
    Load logs into a Pandas DataFrame.
    Returns None if file doesn't exist or is empty.
    """
    if not DATA_FILE.exists():
        return None

    try:
        df = pd.read_csv(DATA_FILE)
        if df.empty:
            return None
        return df
    except Exception:
        return None


# -----------------------------
# SIGNUP / LOGIN / LOGOUT ROUTES
# -----------------------------

@app.route("/signup", methods=["GET", "POST"])
def signup():
    """
    Simple sign-up page.
    Stores new users in the in-memory USERS dict and logs them in.
    """
    error = None

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        confirm = request.form.get("confirm_password") or ""

        if not name or not email or not password or not confirm:
            error = "Please fill out all fields."
        elif password != confirm:
            error = "Passwords do not match."
        elif email in USERS:
            error = "An account with that email already exists."
        else:
            # Create the new user
            USERS[email] = {
                "password": password,
                "name": name
            }
            # Log them in immediately
            session["user_email"] = email
            session["user_name"] = name
            return redirect(url_for("index"))

    return render_template("signup.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    """
    Simple login page using the USERS dict above.
    Demo account is still available:
        Email: student@example.com
        Password: password123
    """
    error = None

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        user = USERS.get(email)
        if user and user["password"] == password:
            # login success
            session["user_email"] = email
            session["user_name"] = user["name"]
            return redirect(url_for("index"))
        else:
            error = "Invalid email or password."

    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    """
    Clear the session and send user back to login page.
    """
    session.clear()
    return redirect(url_for("login"))


# -----------------------------
# ROUTES
# -----------------------------

@app.route("/")
@login_required
def index():
    # Simple home page
    return render_template("index.html")


@app.route("/quiz", methods=["GET", "POST"])
@login_required
def quiz():
    if request.method == "POST":
        # Calculate score from q1–q8
        score = calculate_quiz_score(request.form)
        challenge_key = recommend_challenge(score)

        # You could also pass score in the URL if you want to use it in result.html
        return redirect(url_for("result", challenge_key=challenge_key))

    # GET: show the quiz form
    return render_template("quiz.html")

@app.route("/result")
@login_required
def result():
    challenge_key = request.args.get("challenge_key", "soft")
    challenge = CHALLENGES.get(challenge_key, CHALLENGES["soft"])
    return render_template("result.html", challenge_key=challenge_key, challenge=challenge)


@app.route("/log", methods=["GET", "POST"])
@login_required
def log_progress():
    if request.method == "POST":
        # If date is blank, use today's date
        log_date = request.form.get("date") or date.today().isoformat()
        challenge_key = request.form.get("challenge_key", "soft")

        # Checkboxes – they come through as 'on' if checked
        did_workout = 1 if request.form.get("did_workout") == "on" else 0
        drank_water = 1 if request.form.get("drank_water") == "on" else 0
        did_reading = 1 if request.form.get("did_reading") == "on" else 0
        followed_diet = 1 if request.form.get("followed_diet") == "on" else 0

        # Example expression: all tasks done if all values are 1
        all_tasks_done = 1 if (did_workout and drank_water and did_reading and followed_diet) else 0

        row = {
            "user_email": session.get("user_email"),
            "date": log_date,
            "challenge_key": challenge_key,
            "did_workout": did_workout,
            "drank_water": drank_water,
            "did_reading": did_reading,
            "followed_diet": followed_diet,
            "all_tasks_done": all_tasks_done,
        }

        save_log_row(row)

        return redirect(url_for("stats"))

    # GET: show logging form
    return render_template("log.html", challenges=CHALLENGES)


@app.route("/stats")
@login_required
def stats():
    df = load_logs_df()

    if df is None:
        return render_template("stats.html", has_data=False)

    user_email = session.get("user_email")

    # Make sure we have per-user data
    if "user_email" not in df.columns:
        return render_template("stats.html", has_data=False)

    # Only this user's logs
    user_df = df[df["user_email"] == user_email]

    if user_df.empty:
        return render_template("stats.html", has_data=False)

    # ----- NEW LOGIC: compute completion based on challenge length -----

    per_challenge_data = []
    total_completed_days = 0
    total_required_days = 0

    for key, info in CHALLENGES.items():
        challenge_days_required = info["days"]

        ch_df = user_df[user_df["challenge_key"] == key]
        if ch_df.empty:
            continue  # user hasn't logged anything for this challenge

        # Count unique dates where all_tasks_done == 1
        completed_dates = ch_df[ch_df["all_tasks_done"] == 1]["date"].nunique()

        completion_pct = (completed_dates / challenge_days_required) * 100

        per_challenge_data.append({
            "Challenge": info["name"],
            "Days Completed": completed_dates,
            "Total Days": challenge_days_required,
            "Completion %": round(completion_pct, 1)
        })

        total_completed_days += completed_dates
        total_required_days += challenge_days_required

    if not per_challenge_data or total_required_days == 0:
        return render_template("stats.html", has_data=False)

    # Overall completion across all challenges user has started
    overall_completion_rate = (total_completed_days / total_required_days) * 100

    # Create a DataFrame for a nice HTML table
    table_df = pd.DataFrame(per_challenge_data)
    table_html = table_df.to_html(classes="table", index=False, border=0)

    total_logs = len(user_df)

    return render_template(
        "stats.html",
        has_data=True,
        total_logs=total_logs,
        overall_completion_rate=round(overall_completion_rate, 1),
        table_html=table_html,
        per_challenge_data=per_challenge_data   # 👈 for the graph
    )


if __name__ == "__main__":
    app.run(debug=True)
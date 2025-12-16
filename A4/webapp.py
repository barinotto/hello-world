from flask import Flask, render_template, request, redirect, url_for, session, flash
import csv
from pathlib import Path
import pandas as pd
from datetime import date
from functools import wraps
import json

app = Flask(__name__)

# Needed for sessions
app.secret_key = "change_this_to_something_secret" 

# -----------------------------
# CONFIG & DATA STRUCTURES
# -----------------------------

DATA_FILE = Path("data") / "logs.csv"
DATA_FILE.parent.mkdir(exist_ok=True)  # make sure /data exists

USERS_FILE = Path("data") / "users.json"

# -----------------------------
# AUTH / LOGIN HELPERS
# -----------------------------

def login_required(view_func):
    #First step to making sure eveything is secure and requries a loginn before accessing any pages
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "user_email" not in session:
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
    return wrapped_view

# -----------------------------
# HELPER FUNCTIONS
# -----------------------------

# I had used AI to help me with the json file handling for user persistence.
def load_users():
    """Load users from the JSON file or return default users if file doesn't exist."""
    # so basically looks for existing users and if not then use defualt users
    if USERS_FILE.exists():
        try:
            with USERS_FILE.open(mode="r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            # If the file is empty or corrupted, return the default dictionary
            pass
    
    # Default users if file is missing or corrupted
    return {
        "test@test.com": {
            "password": "meeps",
            "name": "Test User"
        },
        "admin@test.com": { 
            "password": "1", 
            "name": "Admin"
        }
    }

def save_users(users_dict):
    # This is to store the new creataed accounts so they can log back in.
    with USERS_FILE.open(mode="w", encoding="utf-8") as f:
        json.dump(users_dict, f, indent=4)

# --- QUIZ & LOGGING HELPERS ---

def recommend_challenge(score: int) -> str:
    # This one recommends the challenge based on the score from a certain range.
    if score >= 20:
        return "hard"
    elif score >= 14:
        return "medium"
    else:
        return "soft"

def init_csv_if_needed():
    #This is incase the csv file doesn't exist yet, it will create it with the headers. This is my ERROR HANDLING for the csv file.
    if not DATA_FILE.exists():
        with DATA_FILE.open(mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()


def save_log_row(row_dict: dict):
    # this is the one where we can save each log entry to the csv file as normal.
    init_csv_if_needed()
    with DATA_FILE.open(mode="a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writerow(row_dict)


def load_logs_df():
    #this createas the pandas dataframe from the csv.
    if not DATA_FILE.exists():
        return None

    try:
        df = pd.read_csv(DATA_FILE)
        if df.empty:
            return None
        return df
    except Exception:
        return None

# -------------------------------
# GLOBAL VARIABLE INITIALIZATION
# -------------------------------

# Load users from JSON file at startup
USERS = load_users() 

# Dictionary using lists & nested dicts
CHALLENGES = {
    "hard": {
        "name": "75 Hard",
        "days": 75,
        "description": "Very intense challenge focused on discipline, strict habits, and no compromises.",
        "tasks": [
            {"key": "did_workout", "description": "Two 45-minute workouts (one must be outside)"},
            {"key": "drank_water", "description": "Drink 1 gallon of water"},
            {"key": "did_reading", "description": "Read 10 pages of a non-fiction book"},
            {"key": "followed_diet", "description": "Follow a strict diet (no cheat meals)"},
            {"key": "took_photo", "description": "Take a daily progress photo"}
        ]
    },
    "medium": {
        "name": "75 Medium",
        "days": 45,
        "description": "Balanced challenge that builds habits with a moderate level of difficulty.",
        "tasks": [
            {"key": "did_workout", "description": "One 45–60 minute workout"},
            {"key": "drank_water", "description": "Drink 80 oz of water"},
            {"key": "did_reading", "description": "Read 5–10 pages"},
            {"key": "followed_diet", "description": "Follow mostly clean eating (few treats allowed)"}
        ]
    },
    "soft": {
        "name": "75 Soft",
        "days": 30,
        "description": "Gentle habit-building challenge focused on consistency and mindset.",
        "tasks": [
            {"key": "did_workout", "description": "20–30 minutes of movement"},
            {"key": "drank_water", "description": "Drink at least 60 oz of water"},
            {"key": "did_reading", "description": "Read or journal for 10 minutes"},
            {"key": "followed_diet", "description": "Aim for generally balanced meals"}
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
    "took_photo",
    "all_tasks_done"
]

# -----------------------------
# SIGNUP / LOGIN / LOGOUT ROUTES
# -----------------------------

@app.route("/signup", methods=["GET", "POST"])
def signup():
    #Simple sign-up page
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
            # *** PERSISTENCE: Save the new user to the JSON file ***
            save_users(USERS) 
            
            # Log them in immediately
            session["user_email"] = email
            session["user_name"] = name
            return redirect(url_for("index"))

    return render_template("signup.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    # Simple login page.
    error = None

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        user = USERS.get(email)
        if user and user["password"] == password:
            # login success
            session["user_email"] = email
            session["user_name"] = user["name"]
            
            # Load saved challenge data into the session
            """ Uses .get(key, False) to ensure it defaults safely for new users """
            session['quiz_complete'] = user.get("quiz_complete", False)
            session['challenge_level'] = user.get("challenge_level")
            
            # Redirect to the stable index page
            return redirect(url_for("index")) 
        else:
            error = "Invalid email or password."

    # If GET request or login failed, render the login template
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    #Clears the session and send user back to login page.
    session.clear()
    return redirect(url_for("login"))

# this one I did have AI help me a lot because there was a lot of confusion trying to get separate admin login and user login pages and overriding certain elements

@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():
    # Dedicated login page for the admin user only.
    admin_email = "admin@test.com" 

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        
        is_admin = (email == admin_email)
        user = USERS.get(email)

        if not is_admin:
            # IMPORTANT: Use flash() here
            flash("Invalid admin credentials.")
        elif user and user["password"] == password:
            session["user_email"] = email
            session["user_name"] = user["name"]
            return redirect(url_for("admin_stats"))
        else:
            # IMPORTANT: Use flash() here
            flash("Invalid admin credentials.")

    # Note: When login fails, we fall through and re-render the template
    return render_template("admin_login.html")

# -----------------------------
# ROUTES
# -----------------------------

@app.route("/")
@login_required
def index():
   # directs to take quiz or view stats if already taken
    quiz_complete = session.get('quiz_complete', False)
    
    # We no longer redirect here. We just show the index.html template.
    return render_template("index.html", quiz_complete=quiz_complete)

#-------------------------------------
# I needed a bit of asssitance from AI for error hangling here because there was a lot of issues trying to get locks and separation once a quiz is taken or acertain account in logged in.
@app.route('/quiz', methods=['GET', 'POST'])
@login_required
def quiz():
    # checking if quiz is done, don't let them take it again via direct URL access
    if session.get('quiz_complete'):
        flash("Quiz already complete. Redirecting to progress logging.")
        return redirect(url_for('log_progress')) 
        
    # --- POST LOGIC (Quiz Submission) ---
    if request.method == 'POST':
        # 1. Calculate Quiz Score
        total_score = 0
        for i in range(1, 9):
            try:
                score_value = int(request.form.get(f'q{i}', 0))
                total_score += score_value
            except ValueError:
                flash("Error processing quiz answers. Please try again.")
                return redirect(url_for('quiz'))
        
        if total_score < 8:
             flash("Please ensure all questions are answered before submitting.")
             return redirect(url_for('quiz'))

        # 2. Determine the challenge level based *only* on the score
        challenge_key = recommend_challenge(total_score)
        
        # 3. Get the full challenge name for the flash message
        challenge_level = CHALLENGES.get(challenge_key, {}).get("name", "75 Soft")

        flash(f"Your Recommended Challenge is: {challenge_level}.")
        
        # 4. SET THE QUIZ COMPLETE FLAG AND SAVE CHALLENGE LEVEL TO SESSION
        session['quiz_complete'] = True 
        session['challenge_level'] = challenge_level

        # 5. Save quiz results to the user's permanent data
        email = session.get("user_email")
        if email in USERS:
            USERS[email]["quiz_complete"] = True
            USERS[email]["challenge_level"] = challenge_level
            save_users(USERS) # Persist the update to the JSON file
        
        # 6. Redirect the user to the log progress page
        return redirect(url_for('log_progress')) 
    
    # GET request: Display the quiz form (only runs if quiz_complete is False)
    return render_template('quiz.html')

@app.route("/log_progress", methods=["GET", "POST"])
@login_required
def log_progress():
    # 1. RETRIEVE CHALLENGE LEVEL from the session
    user_challenge_name = session.get("challenge_level")
    
    # 2. Safety Check: If quiz data is missing, redirect back to quiz.
    if not session.get('quiz_complete') or not user_challenge_name:
        flash("Setup incomplete. Please complete the quiz.")
        return redirect(url_for('quiz'))
        
    # 3. CONVERT NAME to KEY AND GET TASKS (Now expects list of dicts)
    challenge_key = None
    user_challenge_tasks = [] # Initialize as a list
    
    for key, info in CHALLENGES.items():
        if info['name'] == user_challenge_name:
            challenge_key = key
            user_challenge_tasks = info['tasks']
            break
    
    # Fallback/Safety Check
    if not challenge_key:
        challenge_key = "soft"
        user_challenge_tasks = CHALLENGES.get("soft", {}).get("tasks", [])
        user_challenge_name = CHALLENGES.get("soft", {}).get("name", "75 Soft")
        
    # 4. Handle POST request (Logging a day)
    if request.method == "POST":
        log_date = request.form.get("date") or date.today().isoformat()
        
        # Initialize tracking variables and the base row
        row = {
            "user_email": session.get("user_email"),
            "date": log_date,
            "challenge_key": challenge_key, 
        }

        completed_tasks_count = 0
        total_tasks_required = len(user_challenge_tasks)
        
        # FIX: Looping over the list and accessing the "key" from each dictionary
        for task in user_challenge_tasks:
            task_db_key = task["key"] # Get the database key (e.g., 'did_workout')
            
            # Checkbox value is 1 if "on", 0 otherwise
            is_done = 1 if request.form.get(task_db_key) == "on" else 0
            row[task_db_key] = is_done
            
            if is_done:
                completed_tasks_count += 1
        
        # Add tasks that are NOT required by this challenge as 0, 
        # to ensure the database/CSV row is complete.
        # NOTE: Adjust this list if you have more logging keys.
        for key in ["did_workout", "drank_water", "did_reading", "followed_diet","took_photo"]: 
            if key not in row:
                row[key] = 0
        
        # Determine overall completion
        row["all_tasks_done"] = 1 if completed_tasks_count == total_tasks_required else 0
        
        save_log_row(row)
        flash(f"Progress logged successfully for {user_challenge_name}!")
        return redirect(url_for("stats"))

    # 5. GET request: show logging form
    # Pass the user's specific challenge name and tasks (the list of dicts) to the template
    return render_template(
        "log_progress.html", 
        user_challenge_name=user_challenge_name,
        user_challenge_tasks=user_challenge_tasks,
        today=date.today().isoformat() # Pass today's date for the date picker
    )


@app.route("/stats")
@login_required
def stats():
    # Load the entire logs DataFrame
    df = load_logs_df()

    # Get the current user's email
    user_email = session.get("user_email")

    # 1. Initial check for data or column issues
    if df is None or "user_email" not in df.columns:
        # Flash message for the user
        flash("No logs found for your account yet. Log some days first!") 
        return render_template("stats.html", has_data=False)

    # 2. Robust Filtering using Pandas (The final fix for data retrieval)
    # Create a clean column for filtering: lowercase and stripped
    df["user_email_clean"] = df["user_email"].astype(str).str.lower().str.strip()

    # Filter the DataFrame using the cleaned column
    user_df = df[df["user_email_clean"] == user_email]

    # 3. Check for user-specific logs after filtering
    if user_df.empty:
        flash("No logs found for your account yet. Log some days first!")
        return render_template("stats.html", has_data=False)

    # ----- STATISTICS CALCULATION: Compute completion based on challenge length -----

    per_challenge_data = []
    total_completed_days = 0
    total_required_days = 0

    for key, info in CHALLENGES.items():
        challenge_days_required = info["days"]

        # Filter the user's logs for the current challenge key
        ch_df = user_df[user_df["challenge_key"] == key]
        
        if ch_df.empty:
            continue

        # Count unique dates where all tasks were completed
        completed_dates = ch_df[ch_df["all_tasks_done"] == 1]["date"].nunique()

        # Calculation
        completion_pct = (completed_dates / challenge_days_required) * 100

        # Append data for table/display
        per_challenge_data.append({
            "Challenge": info["name"],
            "Days Completed": completed_dates,
            "Total Days": challenge_days_required,
            "Completion %": round(completion_pct, 1)
        })

        # Update totals for overall stats
        total_completed_days += completed_dates
        total_required_days += challenge_days_required

    # 4. Final check: If no completed days were found across all challenges
    if not per_challenge_data or total_required_days == 0:
        flash("Logs found, but no completed challenge days registered yet!")
        return render_template("stats.html", has_data=False)

    # Calculate overall completion rate
    overall_completion_rate = (total_completed_days / total_required_days) * 100

    # Prepare data for HTML table output
    table_df = pd.DataFrame(per_challenge_data)
    table_html = table_df.to_html(classes="table", index=False, border=0)

    # Prepare final render
    total_logs = len(user_df)

    return render_template(
        "stats.html",
        has_data=True,
        total_logs=total_logs,
        overall_completion_rate=round(overall_completion_rate, 1),
        table_html=table_html,
        per_challenge_data=per_challenge_data
    )

# -----------------------------
# ADMIN ROUTE
# -----------------------------

@app.route("/admin_stats")
@login_required
def admin_stats():
    # 1. SECURITY CHECK: Only allow specific admin user(s)
    admin_email = "admin@test.com"
    if session.get("user_email") != admin_email:
        return redirect(url_for("index")) 

    # 2. Load the entire logs DataFrame
    df = load_logs_df()

    if df is None or df.empty:
        return render_template("admin_stats.html", has_data=False)

    # --- Global Statistics Calculation (Existing) ---

    total_logs = len(df)
    unique_users = df["user_email"].nunique()

    total_completed_days = df["all_tasks_done"].sum()
    overall_completion_rate = (total_completed_days / total_logs) * 100 if total_logs > 0 else 0

    challenge_counts_df = df.groupby("challenge_key").size().reset_index(name="Log Count")
    
    user_activity_df = df.groupby("user_email").agg(
        total_logs=("user_email", "size"),
        completed_days=("all_tasks_done", "sum")
    ).reset_index()
    user_activity_df["Completion Rate (%)"] = (user_activity_df["completed_days"] / user_activity_df["total_logs"]) * 100
    user_activity_df["Completion Rate (%)"] = user_activity_df["Completion Rate (%)"].round(1)

    challenge_counts_html = challenge_counts_df.to_html(classes="table", index=False, border=0)
    user_activity_html = user_activity_df.to_html(classes="table", index=False, border=0)

    # ----------------------------------------
    # --- NEW GRAPH DATA PREPARATION ---
    # ----------------------------------------
    
    # Bar Chart Data: Daily Completion Rate (Average completion by day of week)
    df['date'] = pd.to_datetime(df['date'])
    df['day_of_week'] = df['date'].dt.day_name()
    
    # Define the order for days of the week (Monday=0, Sunday=6)
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    # Group by day and calculate the average completion (0 or 1)
    daily_completion = df.groupby('day_of_week')['all_tasks_done'].mean().reset_index()
    
    # Merge with a DataFrame containing all days to ensure 7 rows are present, then sort
    full_day_df = pd.DataFrame(day_order, columns=['day_of_week'])
    daily_completion = full_day_df.merge(daily_completion, on='day_of_week', how='left').fillna(0)
    daily_completion['all_tasks_done'] = (daily_completion['all_tasks_done'] * 100).round(1) # Convert to percentage
    
    return render_template(
        "admin_stats.html",is_admin_page=True,
        has_data=True,
        total_logs=total_logs,
        unique_users=unique_users,
        overall_completion_rate=round(overall_completion_rate, 1),
        
        # Existing table data
        challenge_counts_html=challenge_counts_html,
        user_activity_html=user_activity_html,
        df_head_html=df.head(10).to_html(classes="table", index=False, border=0),
    )

if __name__ == "__main__":
    app.run(debug=True)
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from datetime import datetime

app = Flask(__name__)
app.secret_key = "smartevents2025"

USERS = {
    "students": {},     # filled when students sign up
    "admins": {
        "admin": {"password": "admin123", "otp": "1234", "name": "HODs, Faculty, and Coordinators"},
    }
}

EVENTS        = []      # admin creates events; starts empty
REGISTRATIONS = []      # filled when students register for events
NOTIFICATIONS = []      # filled when students register

# ── Helpers ────────────────────────────────────────────────────────────────────

def get_event(event_id):
    return next((e for e in EVENTS if e["id"] == event_id), None)

# ── Routes: Landing ────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

# ── Routes: Student Sign Up ────────────────────────────────────────────────────

@app.route("/signup/student", methods=["GET", "POST"])
def student_signup():
    error = None
    form  = None
    if request.method == "POST":
        form             = request.form
        username         = form.get("username", "").strip()
        password         = form.get("password", "").strip()
        confirm_password = form.get("confirm_password", "").strip()
        name             = form.get("name", "").strip()
        roll             = form.get("roll", "").strip().upper()
        branch           = form.get("branch", "").strip()
        year             = form.get("year", "").strip()
        section          = form.get("section", "").strip()

        if not all([username, password, confirm_password, name, roll, branch, year, section]):
            error = "All fields are required."
        elif len(password) < 6:
            error = "Password must be at least 6 characters."
        elif password != confirm_password:
            error = "Passwords do not match."
        elif username in USERS["students"]:
            error = "Username already taken. Please choose another."
        elif any(s["roll"] == roll for s in USERS["students"].values()):
            error = "A student with this roll number already exists."
        else:
            USERS["students"][username] = {
                "password": password,
                "name":     name,
                "roll":     roll,
                "branch":   branch,
                "year":     year,
                "section":  section
            }
            session["role"]     = "student"
            session["username"] = username
            session["user"]     = USERS["students"][username]
            return redirect(url_for("student_dashboard"))

    return render_template("student_signup.html", error=error, form=form)

# ── Routes: Student Login ──────────────────────────────────────────────────────

@app.route("/login/student", methods=["GET", "POST"])
def student_login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        students = USERS["students"]
        if username in students and students[username]["password"] == password:
            session["role"]     = "student"
            session["username"] = username
            session["user"]     = students[username]
            return redirect(url_for("student_dashboard"))
        error = "Invalid username or password. New here? Sign up first!"
    return render_template("student_login.html", error=error)

# ── Routes: Admin Login ────────────────────────────────────────────────────────

@app.route("/login/admin", methods=["GET", "POST"])
def admin_login():
    error = None
    step  = request.form.get("step", "credentials")
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        otp      = request.form.get("otp", "").strip()
        admins   = USERS["admins"]
        if step == "credentials":
            if username in admins and admins[username]["password"] == password:
                session["pending_admin"] = username
                return render_template("admin_login.html", step="otp", username=username)
            error = "Invalid credentials."
        elif step == "otp":
            pending = session.get("pending_admin")
            if pending and admins[pending]["otp"] == otp:
                session["role"]     = "admin"
                session["username"] = pending
                session["user"]     = admins[pending]
                session.pop("pending_admin", None)
                return redirect(url_for("admin_dashboard"))
            error = "Invalid OTP. Use 1234."
    return render_template("admin_login.html", step="credentials", error=error)

# ── Routes: Logout ─────────────────────────────────────────────────────────────

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

# ── Routes: Student Dashboard ──────────────────────────────────────────────────

@app.route("/student/dashboard")
def student_dashboard():
    if session.get("role") != "student":
        return redirect(url_for("index"))
    roll   = session["user"]["roll"]
    my_ids = [r["event_id"] for r in REGISTRATIONS if r["roll"] == roll]
    notifs = [n for n in NOTIFICATIONS if n["roll"] == roll and not n["read"]]
    return render_template("student_dashboard.html",
                           events=EVENTS, my_ids=my_ids,
                           notifications=notifs, user=session["user"])

# ── Routes: Event Registration ─────────────────────────────────────────────────

@app.route("/student/register/<int:event_id>", methods=["GET", "POST"])
def register_event(event_id):
    if session.get("role") != "student":
        return redirect(url_for("index"))
    event = get_event(event_id)
    if not event:
        return redirect(url_for("student_dashboard"))
    roll    = session["user"]["roll"]
    already = any(r["event_id"] == event_id and r["roll"] == roll for r in REGISTRATIONS)
    success = False
    if request.method == "POST" and not already:
        payment = request.form.get("payment", "free")
        REGISTRATIONS.append({
            "event_id": event_id,
            "roll":     roll,
            "name":     session["user"]["name"],
            "branch":   session["user"]["branch"],
            "year":     session["user"]["year"],
            "section":  session["user"]["section"],
            "payment":  payment,
            "time":     datetime.now().strftime("%Y-%m-%d %H:%M")
        })
        event["registered"].append(roll)
        NOTIFICATIONS.append({
            "id":    len(NOTIFICATIONS) + 1,
            "roll":  roll,
            "title": f"Registered for {event['name']}!",
            "body":  f"Reminder: event on {event['date']} at {event['time']} — {event['venue']}.",
            "time":  datetime.now().strftime("%Y-%m-%d %H:%M"),
            "read":  False
        })
        success = True
    return render_template("register_event.html", event=event,
                           already=already, success=success, user=session["user"])

# ── Routes: Admin Dashboard ────────────────────────────────────────────────────

@app.route("/admin/dashboard")
def admin_dashboard():
    if session.get("role") != "admin":
        return redirect(url_for("index"))
    return render_template("admin_dashboard.html", events=EVENTS,
                           registrations=REGISTRATIONS, user=session["user"])

# ── Routes: Create Event ───────────────────────────────────────────────────────

@app.route("/admin/create_event", methods=["GET", "POST"])
def create_event():
    if session.get("role") != "admin":
        return redirect(url_for("index"))
    success = False
    if request.method == "POST":
        new_id = (max((e["id"] for e in EVENTS), default=0)) + 1
        fee    = request.form.get("fee", "free")
        evt    = {
            "id":          new_id,
            "name":        request.form.get("name", "").strip(),
            "date":        request.form.get("date", ""),
            "time":        request.form.get("time", ""),
            "venue":       request.form.get("venue", "").strip(),
            "description": request.form.get("description", "").strip(),
            "fee":         fee,
            "amount":      int(request.form.get("amount", 0) or 0),
            "seats":       int(request.form.get("seats", 100)),
            "registered":  [],
            "category":    request.form.get("category", "General")
        }
        EVENTS.append(evt)
        success = True
    return render_template("create_event.html", success=success, user=session["user"])

# ── Routes: Event Detail (Admin) ───────────────────────────────────────────────

@app.route("/admin/event/<int:event_id>")
def event_detail(event_id):
    if session.get("role") != "admin":
        return redirect(url_for("index"))
    event = get_event(event_id)
    regs  = [r for r in REGISTRATIONS if r["event_id"] == event_id]
    return render_template("event_detail.html", event=event, registrations=regs, user=session["user"])

# ── Chatbot API ────────────────────────────────────────────────────────────────

CHATBOT_RESPONSES = {
    "hi":           "Hello! 👋 I'm the Smart Events Assistant. How can I help you today?",
    "hello":        "Hi there! Ask me about events, registration, payments, or notifications.",
    "events":       "Visit your dashboard to see all available events and register for them!",
    "register":     "To register: go to your dashboard → click on an event → choose payment mode → submit!",
    "payment":      "We accept Free registration, PhonePe, GPay, and QR Code payments.",
    "notification": "You'll get a notification after registering, and reminders 1 day and 1 hour before the event.",
    "fee":          "Some events are free; others require online payment via PhonePe, GPay, or QR scan.",
    "cancel":       "Contact the admin to cancel a registration. Email: admin@college.edu",
    "deadline":     "Registration closes 2 hours before the event starts.",
    "venue":        "Venues are listed on each event card on your dashboard.",
    "signup":       "New here? Click 'Create an account' on the Student login page to sign up!",
    "help":         "I can help with: events, register, payment, notification, fee, deadline, venue, signup. Just ask!",
}

@app.route("/chatbot", methods=["POST"])
def chatbot():
    msg   = request.json.get("message", "").lower().strip()
    reply = "I'm not sure about that. Try: events, registration, payment, notifications. Type 'help' for all options!"
    for key, val in CHATBOT_RESPONSES.items():
        if key in msg:
            reply = val
            break
    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(debug=True)

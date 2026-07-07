# Smart College Events Dashboard

A Flask-based web application for managing college events with Student and Admin portals.

## Project Structure

```
smart_events/
├── app.py                  ← Flask backend (routes, mock data, chatbot API)
├── requirements.txt
└── templates/
    ├── base.html           ← Shared layout, design system, chatbot, QR modal
    ├── index.html          ← Landing page (Student / Admin role selection)
    ├── student_login.html  ← Student login form
    ├── admin_login.html    ← Admin login (credentials + OTP in 2 steps)
    ├── student_dashboard.html ← Browse events + notifications
    ├── register_event.html ← Event registration + payment selection
    ├── admin_dashboard.html   ← Admin overview + stats + tables
    ├── create_event.html   ← Create new event form
    └── event_detail.html   ← View registered students per event
```

## Features
- **Student Portal**: Login → View events → Register → Choose payment (Free / PhonePe / GPay / QR Code)
- **Admin Portal**: OTP-secured login → Create events (with calendar) → View registrations per event
- **Notifications**: Shown on student dashboard (1 day / 1 hour before event)
- **Chatbot**: Floating assistant answering FAQs about events
- **QR Payment**: Scan-to-pay model with demo QR code

## Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
python app.py

# 3. Open in browser
http://127.0.0.1:5000
```

## Demo Credentials

| Role    | Username  | Password   | OTP  |
|---------|-----------|------------|------|
| Student | student1  | pass123    | —    |
| Student | riya      | riya123    | —    |
| Admin   | admin     | admin123   | 1234 |

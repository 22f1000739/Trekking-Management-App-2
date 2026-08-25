# Trekking Management System — MAD 2

A full-stack Trekking Management System developed for the MAD 2 project.

The application provides role-based functionality for Admin, Staff, and Trekker users. It includes trek management, booking management, JWT authentication, Redis caching, Celery background jobs, asynchronous CSV export, daily reminders, and monthly reports.

---

## 1. Technology Stack

### Backend
- Python
- Flask
- Flask-SQLAlchemy
- Flask-JWT-Extended
- SQLite
- Redis / Memurai
- Celery

### Frontend
- Vue 3
- Vite
- Axios
- Bootstrap

---

## 2. User Roles

The system has three roles:

### Admin
- Manage users and staff
- Manage treks
- View system statistics
- View bookings
- Manage staff-related requests

### Staff
- View assigned treks
- View booking requests
- Approve or reject booking requests
- Manage trek-related operations

### Trekker
- Register and log in
- View available treks
- Search treks
- Book treks
- View booking history
- Cancel bookings
- Download booking history as CSV
- Manage profile information

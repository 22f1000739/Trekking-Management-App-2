
# Trekking Management System 🏔️

A full-stack web application developed as part of the Modern Application Development II (MAD II) academic project.

The Trekking Management System provides a platform for managing trekking activities, user registrations, bookings and trek operations through three different user roles: Admin, Staff and Trekker.

## 🚀 Key Features

### 1. User Authentication and Role Management
- User registration and login.
- JWT-based authentication.
- Role-based access control for Admin, Staff and Trekker.
- Password hashing for secure password storage.
- Separate dashboards and functionalities for each role.

### 2. Admin Features
- View dashboard statistics.
- Manage trekking activities.
- Create, update and delete trek details.
- Manage staff accounts.
- Assign staff members to treks.
- View and manage user accounts.
- View all bookings and booking information.

### 3. Staff Features
- View assigned treks.
- Manage assigned trek details.
- View trek participants.
- Approve or reject booking requests.
- Access staff dashboard.

### 4. Trekker Features
- Register and log in.
- Browse available treks.
- Search and filter treks.
- View trek details.
- Book trekking activities.
- View booking history.
- Cancel bookings.
- Update profile information.
- Export booking history as a CSV file.

### 5. Background Tasks and Notifications
- Asynchronous CSV export using Celery.
- Daily reminders for upcoming treks.
- Monthly trekking activity reports for administrators.
- Email notifications for completed background tasks.

### 6. Caching
- Redis-based caching for trek information.
- Cache expiration and invalidation when trek information changes.
- Helps reduce repeated database queries.

## 🛠️ Technology Stack

### Frontend
- Vue.js 3
- Vue Router
- Axios
- Bootstrap
- Vite

### Backend
- Python
- Flask
- Flask-SQLAlchemy
- Flask-JWT-Extended
- Flask-CORS

### Database and Background Processing
- SQLite
- Redis
- Celery

### Development Tools
- Git
- GitHub
- Visual Studio Code

## 🏗️ Project Structure

```text
trekking_management/
│
├── backend/
│   ├── models/
│   ├── routes/
│   ├── tasks/
│   ├── app.py
│   ├── cache.py
│   ├── celery_app.py
│   ├── config.py
│   ├── decorators.py
│   ├── seed.py
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── components/
    │   ├── router/
    │   ├── services/
    │   ├── stores/
    │   └── views/
    ├── package.json
    └── vite.config.js
```

## ⚙️ Installation and Setup

### Prerequisites

Make sure you have the following installed:

- Python
- Node.js and npm
- Redis (or Memurai on Windows)

### 1. Clone the Repository

```bash
git clone https://github.com/22f1000739/Trekking-Management-App-2.git
```

Navigate to the project directory:

```bash
cd Trekking-Management-App-2/22f1000739/trekking_management
```

### 2. Set Up the Backend

Navigate to the backend folder:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Configure the application secrets and environment settings before running the application.

Initialize the database:

```bash
python seed.py
```

Start the Flask backend:

```bash
python app.py
```

The backend runs at:

`http://localhost:5000`

### 3. Set Up the Frontend

Open another terminal and navigate to the frontend directory:

```bash
cd 22f1000739/trekking_management/frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

The frontend runs at:

`http://localhost:5173`

### 4. Start Redis and Celery

Make sure Redis or Memurai is running locally.

From the backend directory, start the Celery worker:

```bash
celery -A celery_app.celery worker --loglevel=info --pool=solo
```

In another terminal, start Celery Beat for scheduled tasks:

```bash
celery -A celery_app.celery beat --loglevel=info
```

## 🔐 Authentication and Access Control

The application uses JSON Web Tokens (JWT) to authenticate users.

- Authentication tokens are issued during login.
- User roles are included in JWT claims.
- Protected backend routes verify authentication and user roles.
- Different permissions are provided for Admin, Staff and Trekker users.

## 📌 Learning Outcomes

Through this project, the development process involved working with:

- Full-stack application development.
- Frontend and backend integration.
- REST API development and consumption.
- Database modelling and management.
- JWT authentication and role-based access control.
- Redis caching.
- Asynchronous task processing using Celery.
- Scheduled background jobs and notifications.

## 👨‍💻 Project Information

**Project:** Trekking Management System  
**Course:** Modern Application Development II (MAD II)  
**Institution:** Indian Institute of Technology Madras

---

*Developed as an academic project to explore full-stack web application development and backend technologies.*

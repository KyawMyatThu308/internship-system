# internship-system

DTI412 Lab 05: Django Authentication, Access Control & Security.

A **Smart Internship Management System** built with Django. It has a custom user
model, session login and logout, role-based access control (RBAC) with Django
Groups, and secrets kept in a `.env` file.

## Roles

| Role | Responsibility | Access |
|------|----------------|--------|
| Student | Submit and track internship requests | Own data and the student dashboard |
| Lecturer | Review and approve internship requests | `/lecturer/` reviewer dashboard |
| Admin | Manage users, roles and settings | `/admin/` |

## Setup (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file in the project root (copy `.env.example`) and set your own values:

```
SECRET_KEY=your-own-long-random-secret
DEBUG=True
```

The `.env` file is excluded from Git. Never commit it.

```powershell
python manage.py migrate
python manage.py createsuperuser
python seed_roles.py
python manage.py runserver
```

Open http://127.0.0.1:8000/ and log in.

`seed_roles.py` creates the Student, Lecturer and Admin groups and two demo accounts
(`student1`, `lecturer1`) for local testing only.

## Pages

| URL | Who can open it |
|-----|-----------------|
| `/login/` | Everyone |
| `/dashboard/` | Logged-in users |
| `/lecturer/` | Lecturer group and superusers (others get 403) |
| `/admin/` | Staff |

## Tests

```powershell
python manage.py test accounts
```

## Author

Kyaw Myat Thu (KyawMyatThu308)

# Digital Learning Course Platform

## Project Overview

A backend application built using Python, Django and Django REST Framework for managing online learning courses.

The platform allows learners to enroll in published courses, complete lessons sequentially, track their learning progress and receive certificates after completing all required lessons.

Instructors can create and manage their own courses and lessons. Administrators can manage all courses and lessons.

## Technologies Used

- Python
- Django
- Django REST Framework
- SQLite
- Django Authentication
- Django Groups for role-based access control

## User Roles

### Learner
- View published courses.
- Enroll in courses.
- Complete lessons in sequence.
- View learning progress.
- Retrieve earned certificates.

### Instructor
- Create courses.
- View, update and delete their own courses.
- Add, update and delete lessons in their own courses.

### Admin
- Manage all courses and lessons.
- Manage users and groups through Django Admin.

## Project Setup

### 1. Clone the repository

```bash
git clone https://github.com/Vishnupriyashiju/digital_learning
cd digital_learning_platform
```

### 2. Create and activate virtual environment

Windows:

```bash
python -m venv myenv
myenv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install django djangorestframework
```

### 4. Apply migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create superuser

```bash
python manage.py createsuperuser
```

### 6. Run the development server

```bash
python manage.py runserver
```

Application URL:

`http://127.0.0.1:8000/`

Django Admin:

`http://127.0.0.1:8000/admin/`

## Role Configuration

The application uses Django Groups for role-based access.

Create the following groups through Django Admin:

- Learner
- Instructor

Assign users to their respective groups. The administrator is represented by a Django superuser.

## API Endpoints
Method    Endpoint                                      Description

GET       /api/courses/                                List published courses
GET       /api/courses/{id}/                           View course details and lessons
POST      /api/courses/{id}/enroll/                    Enroll in a course
POST      /api/lessons/{id}/complete/                  Complete a lesson
GET       /api/enrollments/{id}/progress/              View learning progress
GET       /api/certificates/{reference}/               Retrieve certificate
POST      /api/instructor/courses/                    Create a course
GET       /api/instructor/courses/{id}/               Retrieve own course
PUT/PATCH /api/instructor/courses/{id}/               Update own course
DELETE    /api/instructor/courses/{id}/               Delete own course
POST      /api/instructor/lessons/                    Create a lesson
GET       /api/instructor/lessons/{id}/               Retrieve own lesson
PUT/PATCH /api/instructor/lessons/{id}/               Update own lesson
DELETE    /api/instructor/lessons/{id}/               Delete own lesson

## Sample API Requests

### 1. Create a course

POST `/api/instructor/courses/`

```json
{
    "title": "Python Programming",
    "description": "Learn Python from basics"
}
```

New courses are created with Draft status.

### 2. Enroll in a course

POST `/api/courses/1/enroll/`

No request body is required. The authenticated learner is enrolled automatically.

### 3. Complete a lesson

POST `/api/lessons/1/complete/`

No request body is required. The server checks enrollment and lesson prerequisites.

### 4. View progress

GET `/api/enrollments/1/progress/`

Example response:

```json
{
    "total_required_lessons": 4,
    "completed_required_lessons": 2,
    "progress_percentage": 50.0
}
```

### 5. Retrieve certificate

GET `/api/certificates/{reference}/`

The certificate is generated automatically when all required lessons are completed.

## Business Rules

- Only published courses are available through learner course listing and detail APIs.
- A learner can enroll in a course only once.
- Lessons must be completed in sequence when earlier required lessons exist.
- Optional lessons do not affect the progress percentage.
- Progress is calculated on the server.
- A certificate is generated after all required lessons are completed.
- Duplicate completion requests do not create duplicate progress records or certificates.
- Instructors can manage only their own courses and lessons.
- Unauthenticated users cannot access protected APIs.

## Database Design

The application uses the following models:

- Course
- Lesson
- Enrollment
- LessonProgress
- Certificate

Database constraints enforce unique lesson sequences within a course, unique learner-course enrollments, unique lesson progress records per enrollment and one certificate per enrollment.

## Running Automated Tests

Run all application tests using:

```bash
python manage.py test courses
```

The tests cover enrollment, duplicate enrollment, lesson completion, prerequisites, certificate generation, progress calculation and role-based permissions.

## Concurrency and Data Integrity

Database-level unique constraints prevent duplicate enrollment, lesson progress and certificates.

The lesson completion service uses `transaction.atomic()` to group related database operations into a transaction. `get_or_create()` is used for idempotent record creation, backed by database uniqueness constraints.

For production deployment, concurrent operations should also be tested against the selected production database and appropriate locking or retry handling added where necessary.

## Assumptions and Limitations

- Django's built-in authentication system is used.
- Django Groups represent Learner and Instructor roles.
- A Django superuser represents the Admin role.
- SQLite is used for development.
- This project provides backend APIs only; no frontend is included.
- Production deployment would require additional security, database and concurrency hardening.

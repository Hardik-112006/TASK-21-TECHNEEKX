# ConnectSphere — Django Professional Networking Platform

ConnectSphere is a full-fledged, production-style professional networking web application built with Python and Django. Inspired by modern professional networking platforms, ConnectSphere features original branding, visual design, database schema, and custom component architecture.

---

## Tech Stack

- **Backend**: Python 3.14, Django 6.1, Django ORM
- **Database**: SQLite3 (Normalized relational schema)
- **Frontend**: HTML5, CSS3, JavaScript, Django Templates, Bootstrap 5, Font Awesome icons
- **Security**: Django CSRF Protection, Password Hashing, Authentication Decorators & Mixins, Open Redirect Prevention, Authorization Checks

---

## App Architecture & Features

ConnectSphere enforces strict separation of concerns across 8 custom Django app modules:

1. **`accounts`**: Custom User model (`AbstractUser`), Registration, Login/Logout views, Authentication forms with email/username support, open redirect protection, and signals.
2. **`profiles`**: Public & Self User Profiles, Profile Header & Banner, Headline, Bio/About, Location, Website, Phone, Profile Picture uploads, Work Experience CRUD, Education history CRUD, and Skill management with authorization controls.
3. **`network`**: Professional Network Hub dashboard (`/network/`), Follow & Unfollow mechanism, Connection Requests (`pending`, `accepted`, `rejected`, `cancelled`), Request Withdrawal, Connection Removal, Follower/Following lists, and People You May Know recommendations.
4. **`posts`**: Feed Posts, Comments, and Likes.
5. **`companies`**: Company directory and organization profiles.
6. **`jobs`**: Job postings, search/filters, and Job Applications.
7. **`direct_messages`**: 1-to-1 User Direct Messaging and unread status.
8. **`user_notifications`**: Real-time activity notifications (requests, likes, comments, messages).

---

## Database Schema (Core Models)

- **`User`**: Custom user extending `AbstractUser` with unique email constraint.
- **`Profile`**: Auto-created via Django signal `post_save` on `User`.
- **`Experience`**, **`Education`**, **`Skill`**: Related professional profile entities.
- **`Company`**: Organization entity supporting job postings.
- **`Post`**, **`Comment`**, **`Like`**: Content and social interactions (`unique_together` on user/post like).
- **`Follow`**, **`Connection`**: Social connections with database `CheckConstraint` preventing self-follow and self-connection.
- **`Job`**, **`JobApplication`**: Career opportunities & candidate applications (`unique_together` on job/applicant).
- **`Message`**: Direct messages with read status.
- **`Notification`**: Activity alerts targeted to users.

---

## Getting Started & Installation

### 1. Prerequisites
- Python 3.10+
- Git

### 2. Setup Environment
```bash
# Clone or open project directory
cd d:\PROJECTS\LINKEDIN

# Create and activate virtual environment (optional)
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Unix/macOS:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
python -m pip install django pillow
```

### 4. Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Superuser (Admin Access)
```bash
python manage.py createsuperuser
```

### 6. Run Development Server
```bash
python manage.py runserver
```
Navigate to `http://127.0.0.1:8000/` in your browser.

---

## Running Test Suite

Execute all automated unit tests:
```bash
python manage.py test
```

Run specific app tests:
```bash
python manage.py test accounts profiles network
```

---

## Development History & Git Commits

### Stage 1: Foundation, Database Schema & Authentication
- `feat: initialize django project and app structure`
- `feat: add core database schema and migrations`
- `feat: implement authentication and admin configuration`
- `fix: resolve model check constraints and enhance authentication error handling`
- `fix(accounts): refine open redirect validation, username/email whitespace handling, and test coverage`

### Stage 2: User Profiles, Experience, Education, Skills, Followers & Connections
- `feat: implement user profiles and professional information`
- `feat: implement follow and follower system`
- `feat: implement connection request system`

# ConnectSphere — Professional Networking Platform

ConnectSphere is a full-fledged, production-ready professional networking web application built with Python and Django. Inspired by modern professional networking platforms, ConnectSphere features a unique custom visual design system, glassmorphism UI elements, micro-animations, vibrant gradients, dynamic feed algorithms, recruitment & job portals, private messaging, system-wide notifications, and global search.

---

## Technical Stack

- **Backend**: Python 3.14, Django 6.1
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, JavaScript, Django Templates, Bootstrap 5.3, Font Awesome 6.5
- **Authentication**: Custom Django `User` model (`AbstractUser`), dual login (Username or Email), session management

---

## Installed Apps & Architecture

1. **`accounts`**: Custom User model with unique email constraint, dual registration and login, authentication signal handlers.
2. **`profiles`**: Public profile views, profile picture uploads, headline, bio, experience timeline CRUD, education CRUD, and skill management.
3. **`network`**: Connection request lifecycle (Send, Accept, Reject, Cancel, Remove), Follow/Unfollow system, Network dashboard hub, and Followers/Following user lists.
4. **`posts`**: Personalized feed architecture, post creation with photo attachments, post editing/deletion with authorization, real-time AJAX post liking/unliking, comment creation/editing/deletion, and post keyword/author search.
5. **`companies`**: Company profile registry (`/companies/`), company creation and owner editing (`/companies/create/`, `edit/`), company details, industry & location tagging, and linked open job vacancies.
6. **`jobs`**: Full recruitment portal (`/jobs/`), job vacancy posting, editing, deactivating/closing, multi-field search and filtering (`q`, `location`, `job_type`, `experience_level`, `company`), job application workflow with cover letters & resume uploads, candidate status management (`submitted`, `reviewing`, `shortlisted`, `accepted`, `rejected`), applicant review dashboard for job posters, and duplicate application prevention.
7. **`direct_messages`**: Two-column private messaging system (`/messages/`), thread view, message sending, read/unread status tracking, user search, and recipient authorization.
8. **`user_notifications`**: System-wide notification hub (`/notifications/`), unread badge count context processor, event triggers (connections, follows, likes, comments, applications, messages), mark as read, and mark all as read.

---

## Features Implemented So Far

### Stage 1: Foundation & Authentication
- Custom `User` model (`accounts.User`) extending `AbstractUser`.
- Dual login functionality (by Username OR Email address).
- Signal-driven automatic `Profile` creation upon registration.
- Custom styled UI forms for Register & Login.
- Fully registered Django Admin panel across all 8 apps.

### Stage 2: Profiles, Followers & Connections
- **Profile Detail & Edit**: View public profiles (`/profile/<username>/`) and edit personal profile info (`/profile/edit/`).
- **Professional Timelines**: Add, Edit, Delete Experience (`/profile/experience/add/`, `edit/<id>/`, `delete/<id>/`) and Education (`/profile/education/add/`, `edit/<id>/`, `delete/<id>/`).
- **Skills Management**: Add/Remove skills dynamically from profile.
- **Follow & Unfollow System**: Toggle follow state (`/network/follow/<username>/`, `/network/unfollow/<username>/`), view followers and following lists.
- **Connection Request Lifecycle**: Send, Accept, Reject, Cancel, Remove.
- **Network Dashboard**: Hub displaying incoming/outgoing pending requests, connections, and suggested connections.

### Stage 3: Social Feed, Posts, Likes & Comments
- **Personalized Feed (`/posts/feed/`)**: Prioritizes posts from user's own account, active connections, and followed members.
- **Post Search (`?q=`)**: Live keyword filtering across post content and author names/usernames.
- **Post CRUD & Media**: Post creation with photo attachments, edit, delete with author HTTP 403 checks.
- **Interactive Like & Comment System**: Dynamic AJAX likes, comment CRUD with authorization.

### Stage 4: Companies, Jobs & Job Applications
- **Company Management (`/companies/`)**: Register organization profile, logo upload, location/industry tagging, website link, and open vacancy listings.
- **Job Vacancy Posting & Editing (`/jobs/create/`, `/jobs/<id>/edit/`)**: Post jobs with job type (Full-time, Part-time, Contract, Remote, Internship), experience level (Entry, Mid, Senior, Executive), salary range, and deadline. Poster toggle to close or reopen listing.
- **Multi-Field Job Search & Filter**: Filter vacancies by title/keywords (`q`), location, job type, experience level, and company.
- **Job Application Workflow (`/jobs/<id>/apply/`)**: Submit applications with cover letter and optional resume file upload (`.pdf`/`.doc`).
- **Duplicate Prevention**: Database constraints preventing duplicate applications.
- **Applicant Review Dashboard (`/jobs/<id>/applications/`)**: Poster-only portal to view applicant cover letters, download resumes, and update statuses (`submitted`, `reviewing`, `shortlisted`, `accepted`, `rejected`).
- **Applicant Tracking (`/jobs/my-applications/`)**: User view of submitted job applications and real-time review statuses.

### Stage 5: Private Messaging, Notifications & Global Search
- **Private Messaging System (`/messages/`)**:
  - Two-column responsive interface with conversations list on left (with unread badges, latest message preview, user search) and active conversation thread on right.
  - Message creation, conversation history, mark incoming messages as read.
  - Strict security: Only thread participants can access conversation data.
- **Notifications Hub (`/notifications/`)**:
  - Automatically triggers notifications for connection requests, accepted connections, follows, post likes, post comments, job applications, and new direct messages.
  - Global context processor displaying live unread notification and message badges in the navigation bar.
  - Individual "Mark as Read" (with link redirection) and "Mark All as Read" actions.
- **Unified Global Search (`/search/`)**:
  - Single search query `q` executed across People (Name, Username, Headline, Bio, Location, Skills), Companies (Name, Industry, Description, Location), Jobs (Title, Company, Location, Description), and Posts (Content, Author Name).
  - Filter tabs (All, People, Companies, Jobs, Posts) with result count badges and empty query landing state.

---

## Verification & Testing

Run all unit tests across the codebase:

```bash
python manage.py test
```

System Check:
```bash
python manage.py check
```

Current Test Coverage: **Unit tests passing cleanly (100% OK)**.

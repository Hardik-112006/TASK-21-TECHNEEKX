# ConnectSphere — Professional Networking Platform

ConnectSphere is a full-featured, enterprise-ready professional networking web application built with Python and Django. Designed to emulate modern professional networking platforms, ConnectSphere features a custom visual design system with glassmorphism cards, dynamic feeds, recruitment portals, candidate tracking, two-column real-time messaging, system-wide notification engines, unified global search, custom error handling, and responsive layouts across desktop, tablet, and mobile screens.

---

## Technical Stack

- **Backend Framework**: Python 3.14, Django 6.1
- **Database**: SQLite3 (Development / Production ready schema)
- **Frontend Architecture**: HTML5, Vanilla CSS3 (Custom Glassmorphism Design System), JavaScript (AJAX Likes & Dynamic UI), Bootstrap 5.3, Font Awesome 6.5
- **Authentication**: Custom Django `User` model (`AbstractUser`), dual login (Username or Email address), session management, password security forms

---

## Installed Apps & Architecture

1. **`accounts`**: Custom User model (`accounts.User`) enforcing unique email constraints, dual authentication (username/email), login/register controllers, settings management (`/accounts/settings/`), and signal handlers.
2. **`profiles`**: Public profile views, profile avatar upload handling, headline, bio, experience timeline CRUD, education timeline CRUD, and skills chip management.
3. **`network`**: Connection request lifecycle (Send, Accept, Reject, Cancel, Remove), Follow/Unfollow engine, Network dashboard hub, and Followers/Following user lists.
4. **`posts`**: Personalized feed architecture, post creation with photo attachments, post edit/delete authorization, real-time AJAX post likes, comment CRUD, and keyword search.
5. **`companies`**: Organization registry (`/companies/`), company creation & editing, logo uploads, industry & location tags, and linked open job vacancies.
6. **`jobs`**: Recruitment portal (`/jobs/`), job posting/editing, status toggles (open/closed), multi-field search and filter (`q`, `location`, `job_type`, `experience_level`, `company`), job application workflow with cover letters & resume uploads, candidate status management (`submitted`, `reviewing`, `shortlisted`, `accepted`, `rejected`), applicant review dashboard for recruiters, and duplicate application prevention.
7. **`direct_messages`**: Two-column private messaging system (`/messages/`), thread view, message sending, read status tracking, contact selection search, and recipient access authorization.
8. **`user_notifications`**: Real-time notification hub (`/notifications/`), unread count context processor, event-driven triggers (connections, follows, likes, comments, applications, messages), mark as read, and mark all as read.

---

## Database Schema & Relationships

```mermaid
erDiagram
    User ||--o| Profile : "has one"
    User ||--o{ Experience : "has many"
    User ||--o{ Education : "has many"
    User ||--o{ Skill : "has many"
    User ||--o{ Post : "authors"
    User ||--o{ Comment : "authors"
    User ||--o{ Message : "sends/receives"
    User ||--o{ Notification : "receives"
    User ||--o{ JobApplication : "applies"
    Company ||--o{ Job : "posts"
    Job ||--o{ JobApplication : "receives"
    Post ||--o{ Comment : "has"
    Post }|--|{ User : "liked by (PostLike)"
```

### Key Models
- **`accounts.User`**: Custom user entity extending `AbstractUser` with unique email constraint.
- **`profiles.Profile`**: One-to-One relationship with `User` containing headline, bio, location, website, phone, profile picture.
- **`profiles.Experience`**: ForeignKey to `User` for title, company name, start/end date, description, current status.
- **`profiles.Education`**: ForeignKey to `User` for institution, degree, field of study, start/end date.
- **`profiles.Skill`**: ForeignKey to `User` for skill name with unique composite constraint (`user`, `name`).
- **`network.ConnectionRequest`**: Sender (User), Receiver (User), Status (`pending`, `accepted`, `rejected`).
- **`network.Follow`**: Follower (User), Following (User) with unique composite constraint (`follower`, `following`).
- **`posts.Post`**: Author (User), content text, optional image, timestamp.
- **`posts.PostLike`**: Post, User with unique constraint (`post`, `user`).
- **`posts.Comment`**: Post, Author (User), content text, timestamp.
- **`companies.Company`**: Owner (User), name, logo, industry, location, website, description.
- **`jobs.Job`**: Posted_by (User), Company, title, location, description, job_type, experience_level, salary, deadline, is_active toggle.
- **`jobs.JobApplication`**: Job, Applicant (User), cover_letter, resume file upload, status, submitted_at. Unique constraint (`job`, `applicant`).
- **`direct_messages.Message`**: Sender (User), Receiver (User), content, is_read, timestamp.
- **`user_notifications.Notification`**: Recipient (User), Sender (User), notification_type, message, target_url, is_read, timestamp.

---

## Installation & Local Setup

### 1. Clone Repository & Create Virtual Environment
```bash
git clone https://github.com/user/connectsphere.git
cd connectsphere
python -m venv venv
```

### 2. Activate Virtual Environment
- **Windows**:
  ```bash
  venv\Scripts\activate
  ```
- **macOS/Linux**:
  ```bash
  source venv/bin/activate
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run Migrations & Create Superuser
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Start Local Development Server
```bash
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your web browser.

---

## Automated Verification & Testing

Execute the complete test suite:

```bash
python manage.py test
```

Execute Django system check & migrations check:

```bash
python manage.py check
python manage.py makemigrations --check
```

**Test Coverage**: **47 automated unit tests passing cleanly (100% OK)** covering authentication, authorization, profiles, network requests, posts, likes, comments, recruitment, messaging, notifications, and global search.

---

## Django Admin Panel

Access the comprehensive Django Admin Dashboard at `/admin/` using your superuser credentials. All 8 installed Django apps are fully registered with custom search, filter, and fieldset configurations:
- **Users & Profiles**: Search by username/email, filter by active state.
- **Network**: Monitor connection requests and follow relationships.
- **Posts & Comments**: Moderate posts, image attachments, and comments.
- **Companies & Jobs**: Oversee organization registries and active job listings.
- **Job Applications**: View applicant cover letters, resume attachments, and review statuses.
- **Direct Messages & Notifications**: Audit message logs and system notifications.

---

## Main Features Overview

- **Authentication & Settings**: Dual username/email login, profile signal creation, account settings page (`/accounts/settings/`) with password change forms.
- **Profiles & Professional Timelines**: Hero banner cover layout, avatar overlay, Experience & Education timelines with modal confirmation dialogs, skills chip management.
- **Network Dashboard**: Manage incoming/outgoing connection requests, follow/unfollow colleagues, view connections and followers/following lists.
- **Social Feed & Interaction**: 3-column feed dashboard with profile completion progress bar, create post widget with image uploads, AJAX like toggling, inline comments, delete confirmation modals.
- **Recruitment & Applicant Tracking**: Create/edit job listings, toggle vacancy status, multi-field search (keyword, location, job type, experience level), application submission with cover letters & resume uploads, duplicate application protection, poster candidate review dashboard.
- **Private Messaging System**: Two-column responsive inbox with active chat thread, chat bubbles, unread notification badges, recipient authorization checks.
- **Notifications Engine**: Live event triggers for connection requests, accepts, follows, post likes, comments, job applications, and messages. Global context processor badge counts.
- **Unified Global Search**: Multi-category query engine searching People, Companies, Jobs, and Posts with category filter pills and empty landing state.
- **Custom Error Handling**: Custom branded `404`, `403`, and `500` error pages.

---

## Future Improvements

1. **PostgreSQL Database Integration**: Migrate SQLite to PostgreSQL for high-concurrency production deployments.
2. **Redis & Django Channels**: Implement WebSockets for real-time WebSocket instant messaging and live notification popups.
3. **Cloud Media Storage (Amazon S3 / Cloudinary)**: Offload user profile photos, company logos, post attachments, and resume PDFs to secure object storage.
4. **Celery & RabbitMQ**: Offload email notifications and asynchronous task execution to background worker queues.
5. **AI Recommendation Engine**: Leverage machine learning algorithms for automated job matching and smart connection recommendations.

---

## UI Screenshots & Visual Design

- **Home Feed**: 3-column dashboard featuring mini profile summary, completion progress bar, post stream, AJAX likes, and recommended connections.
- **Profile Page**: Hero banner cover photo, avatar overlay, call-to-action buttons, experience/education timelines, and skills chips.
- **Messages Inbox**: Two-column responsive layout with conversation list on left and active chat thread with message bubbles on right.
- **Job Portal**: Multi-filter sidebar, job vacancy cards with company logos, application submission modal.

---

## Git Development History

The project was developed incrementally through disciplined, modular commits:

```bash
git log --oneline
```
- `cf3bbdb` — feat: improve jobs messaging search and responsive UI
- `d384924` — feat: improve feed profile and networking UI
- `bd30670` — feat: create professional frontend layout
- `5bf97d2` — feat: implement global search
- `8434f9f` — feat: implement notification system
- `61bfb2b` — feat: implement private messaging system
- `24058b6` — fix(companies,config,jobs): refine admin panels, date input formatting, query parameter sanitization, and settings
- `7c1d155` — docs: update README with Stage 4 company, job, and application features and test coverage
- `e689df5` — feat: implement job applications and search
- `5c1abc9` — feat: implement job listing and management
- `b447c7b` — feat: implement company profiles
- `ba9decf` — docs: update README with Stage 3 features and test coverage
- `309a2da` — feat: implement comments and post interactions
- `ebad63c` — feat: implement post likes
- `241621d` — feat: implement post creation and feed
- `4f37e2f` — feat: implement connection request system
- `728bd0e` — feat: implement follow and follower system
- `d81ed33` — feat: implement user profiles and professional information
- `022d57f` — fix: resolve model check constraints and enhance authentication error handling
- `e442ac6` — feat: implement authentication and admin configuration
- `95df853` — feat: add core database schema and migrations
- `72c3cc2` — feat: initialize django project and app structure

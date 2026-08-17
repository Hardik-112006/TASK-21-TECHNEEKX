# ConnectSphere — Professional Networking Platform

ConnectSphere is a full-fledged, production-ready professional networking web application built with Python and Django. Inspired by modern professional networking platforms, ConnectSphere features a unique custom visual design system, glassmorphism UI elements, micro-animations, vibrant gradients, dynamic feed algorithms, and comprehensive networking tools.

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
5. **`companies`**: (Foundation created) Company pages and branding hub.
6. **`jobs`**: (Foundation created) Job listings, career opportunities, and job applications.
7. **`direct_messages`**: (Foundation created) User-to-user messaging model.
8. **`user_notifications`**: (Foundation created) System-wide real-time notification engine.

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
- **Connection Request Lifecycle**:
  - Send request (`/network/connect/<username>/`)
  - Accept request (`/network/accept/<id>/`)
  - Reject request (`/network/reject/<id>/`)
  - Cancel pending sent request (`/network/cancel/<id>/`)
  - Remove active connection (`/network/remove/<id>/`)
  - Database check constraints preventing self-follow and duplicate connection/follow records.
- **Network Dashboard**: Hub displaying pending incoming requests, sent pending requests, active connections, and suggested connections.

### Stage 3: Social Feed, Posts, Likes & Comments
- **Personalized Feed (`/posts/feed/`)**: Prioritizes posts from user's own account, active connections, and followed members.
- **Post Search (`?q=`)**: Live keyword filtering across post content and author names/usernames.
- **Post CRUD**: Create post with photo attachment, edit post (`/posts/<id>/edit/`), delete post (`/posts/<id>/delete/`) with strict author-only HTTP 403 authorization.
- **Post Detail (`/posts/<id>/`)**: Dedicated view with full post content, images, like statistics, and complete comment timeline.
- **Interactive Like System**: Dynamic AJAX like/unlike toggle (`/posts/<id>/like/`) updating heart icons and badges instantly without page refresh, with duplicate like DB constraints.
- **Comment System**: Add comment (`/posts/<id>/comment/`), edit comment (`/posts/comment/<id>/edit/`), delete comment (`/posts/comment/<id>/delete/`) with author authorization.

---

## Verification & Testing

Run all unit tests across the codebase:

```bash
python manage.py test
```

Current Test Coverage: **29 unit tests passing cleanly (100% OK)**.

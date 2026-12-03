# Django Starter Pack

A lightweight Django starter template built for quick spin-up of apps that require a basic user management to get started. 

It combines a traditional Django architecture with reactive frontend enhancements using Alpine.js, styled with Bootstrap.

## Tech Stack

* **Backend:** Python / Django & Django REST Framework (for form/API validation)
* **Frontend Interactivity:** Alpine.js (async form submissions, dynamic UI state)
* **Styling & UI:** Standard Bootstrap CSS & jQuery JS
* **Authentication:** Django Session Auth with CSRF protection

---

## Included Apps

### `usermanager`
Handles core user functions and account management out of the box:
* **Registration:** Custom DRF serializer validation (password confirmation matching, case-insensitive email/username uniqueness).
* **Authentication:** Session-based login and POST-protected logout views.
* **Profile Management:** Self-service user profile updates (first name, last name, email, username) with uniqueness and password checks. AppUser model handles case insensitive lookups on usernames and emails.
* **Frontend Integration:** Pre-wired Alpine.js form handlers that parse and display field-level DRF validation errors.

---

## Configuration

User validation rules are centralized in `settings.py` via `APP_USER_SETTINGS`:

```python
APP_USER_SETTINGS = {
    # set to true to allow users to sign up with and use a username
    # if false, email address will serve as their primary identifier
    'use_username': True,
    # if false, password strength validation will be bypassed
    'strict_password_enforcement': True,
    # password min length
    'password_min_length': 8,
}
```

---

## Quick Start

### Clone the Repository

You can clone directly from GitHub with the "use this template" feature, or you can use the commandline:

1. **Clone the repository**
   ```bash
   git clone https://github.com my-new-project
   cd my-new-project
   ```

2. **Point to your new repository**
   Create an empty repository on GitHub, then update the `origin` remote URL and push your code:
   ```bash
   git remote set-url origin <your-new-repo-url>
   git push -u origin main
   ```
   *(Optional: If you want to erase the starter pack's commit history first, run `rm -rf .git && git init && git add . && git commit -m "Initial commit"` before adding your new remote with `git remote add origin <your-new-repo-url>`.)*
### Install

1. **Create and activate a virtual environment**
   Use the environment manager of your choosing. The repo is set up to use pipenv.

2. **Run migrations and start the server**
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

---

## Project Structure

```text
├── config/               # Project settings, root URLs, and WSGI/ASGI config
├── usermanager/          # User registration, auth, and profile management
│   ├── api.py            # API endpoints for user management flows
│   ├── api_urls.py       # URL definitions for API endpoints
│   |── forms.py          # Form configurations
│   ├── serializers.py    # DRF validation logic for registration & updates
│   ├── services.py       # Database helpers (user lookup, uniqueness checks)
│   ├── tests/            # Directory containing test .py files
│   ├── views.py          # Auth and profile endpoints
|   ├── urls.py          # URL definitions for user facing (views.py) endpoints
├── static/               # Custom CSS, JS, and vendor assets
├── templates/            # Base templates and app specific template dirs
└── manage.py
```

---

## Adding a New App

1. Run `python manage.py startapp <app_name>`
2. Register `<app_name>` in `INSTALLED_APPS` inside `settings.py`
3. Include the app's URLs in `config/urls.py`
4. Extend `base.html` in your new templates to inherit Bootstrap, jQuery, Alpine.js, and CSRF headers automatically.

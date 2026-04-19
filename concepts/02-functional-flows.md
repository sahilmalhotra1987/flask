# Functional Flows — Flask Web Framework

This document describes the key business processes that Flask implements. Each flow is described in plain English: what triggers it, what steps occur, who is responsible, and what the outcome is.

---

## Flow 1: Handling a Web Request (The Core Loop)

**Business name:** Request-Response Cycle

**Trigger:** A browser or API client sends an HTTP request to the server (by visiting a URL, clicking a link, submitting a form, or making an API call).

```
Visitor requests URL
      |
      v
Flask receives request → Creates Request Context (Request + Session objects)
      |
      v
URL Map consulted → Does any route pattern match?
      |
     YES                        NO
      |                          |
      v                          v
Before-request hooks run    Return 404 "Not Found" to visitor
      |
      v
View function executes (reads Request, Session, runs business logic)
      |
      v
Response assembled (HTML page, JSON data, redirect, file download)
      |
      v
After-request hooks run (add headers, log response)
      |
      v
Session written to browser cookie (if changed)
      |
      v
Response delivered to visitor
      |
      v
Context torn down (DB connections closed, cleanup runs)
```

| Step | Actor | What they do | What they hand off |
|---|---|---|---|
| URL matching | Flask URL map | Finds the right route | Route + extracted URL variables |
| Before-request hooks | Developer-defined | Run authentication checks, load user | Abort (redirect) or pass through |
| View function | Application developer | Business logic, data retrieval | Return value (string, dict, Response) |
| Response assembly | Flask framework | Converts return value to HTTP Response | Complete Response object |
| Session save | Flask framework | Signs session data, sets cookie | Cookie header in Response |
| Teardown | Developer-defined | Closes resources, logs events | Nothing (cleanup only) |

---

## Flow 2: User Registration

**Business name:** New Account Creation

**Trigger:** A visitor submits a registration form with a username and password.

```
Visitor fills registration form → Submits (POST /auth/register)
      |
      v
Flask receives POST request
      |
      v
View reads username and password from form data
      |
      v
Validate: Is username present? Is password present?
      |
     FAIL                       PASS
      |                          |
      v                          v
Show form again             Hash password (one-way encryption)
with error message               |
                                 v
                         Save user record to database
                                 |
                          Success?
                         /        \
                       YES         NO (username taken)
                        |           |
                        v           v
                  Redirect to   Show error:
                  login page   "Username already registered"
```

| Step | Actor | What they do | What they hand off |
|---|---|---|---|
| Form submission | Visitor | Fills and submits registration form | Username + password |
| Validation | Application developer | Checks required fields are present | Error message or validated data |
| Password hashing | Flask/Werkzeug | Converts plain password to secure hash | Hashed password string |
| Database save | Application developer | Inserts new user record | Success or database error |
| Redirect | Flask framework | Sends visitor to login page | 302 Redirect response |

---

## Flow 3: User Login and Session Establishment

**Business name:** Authentication and Identity Confirmation

**Trigger:** A visitor submits the login form with their credentials.

```
Visitor submits login form (POST /auth/login)
      |
      v
Look up user by username in database
      |
  Found?
  /     \
 NO      YES
  |        |
  v        v
Show     Check supplied password against stored hash
error      |
         Match?
         /    \
        NO     YES
         |       |
         v       v
      Show      Clear any existing session
      error          |
                     v
              Store user ID in session
                     |
                     v
              Redirect to home page
```

| Step | Actor | What they do | What they hand off |
|---|---|---|---|
| Credential lookup | Application developer | Queries database by username | User record or None |
| Password verification | Flask/Werkzeug | Compares supplied password with hash | True/False match result |
| Session creation | Flask framework | Stores user ID in signed cookie | Session cookie to browser |
| Redirect | Flask framework | Sends authenticated visitor to home | 302 Redirect |

---

## Flow 4: Protected Page Access (Login Required)

**Business name:** Access Control Enforcement

**Trigger:** A visitor attempts to access a page that requires authentication.

```
Visitor requests protected URL (e.g. /create, /dashboard)
      |
      v
Before-request hook runs: load_logged_in_user
      |
Session contains user_id?
      |
     YES                     NO
      |                       |
      v                       v
Load user from database  g.user = None
      |                       |
      v                       v
g.user = user object    login_required check fires
      |                       |
      v                       v
View function runs      Redirect to /auth/login
(user is authorised)
```

| Step | Actor | What they do | What they hand off |
|---|---|---|---|
| Before-request hook | Application developer | Reads session, queries database | Populates `g.user` |
| Access check | `login_required` decorator | Checks if `g.user` is set | Allows or redirects |
| View execution | Application developer | Serves the protected content | Response to authorised visitor |

---

## Flow 5: Content Creation and Ownership

**Business name:** Authored Content Submission

**Trigger:** A logged-in user submits a new blog post (or similar authored content).

```
Logged-in user submits "Create Post" form (POST /create)
      |
      v
login_required check: user authenticated?
      |
     YES                     NO
      |                       |
      v                       v
Read title and body      Redirect to login
from form data
      |
  Title present?
  /          \
 NO           YES
  |             |
  v             v
Show form    Save post to database
with error   (linked to current user's ID)
                 |
                 v
            Redirect to posts list
```

| Step | Actor | What they do | What they hand off |
|---|---|---|---|
| Authentication gate | `login_required` | Confirms user is logged in | Allows access or redirects |
| Validation | Application developer | Checks required fields | Error or valid data |
| Ownership assignment | Application developer | Links post to `g.user["id"]` | Post record with author |
| Database save | Application developer | Inserts post record | Success or error |

---

## Flow 6: Application Startup and Configuration

**Business name:** Application Initialisation

**Trigger:** A developer or deployment system runs `flask run` or starts a production WSGI server.

```
`flask run` command issued
      |
      v
Flask CLI discovers the application (looks for FLASK_APP env var or common names like app.py)
      |
      v
Flask Application object created (`Flask(__name__)`)
      |
      v
Configuration loaded (from file, environment variables, or object)
      |
      v
Blueprints registered (routes, templates, CLI commands merged in)
      |
      v
Development server started (or handed to production WSGI server)
      |
      v
Application ready to accept requests
```

---

## Flow 7: Background Task Execution (Celery Integration)

**Business name:** Asynchronous Job Processing

**Trigger:** A user action that would take too long to complete within a web request (e.g., generating a report, sending bulk emails).

```
Visitor triggers long-running action via web request
      |
      v
View function submits task to Celery task queue (non-blocking)
      |
      v
View immediately returns a response to visitor ("Processing...")
      |
      v
Celery worker picks up task in background
      |
      v
Task executes (add, process, block operations)
      |
      v
Result stored; visitor can poll for completion
```

This pattern prevents the web server from blocking on slow operations, keeping the application responsive for all visitors while work happens in the background.

---

**What to read next:** [03-business-rules.md](03-business-rules.md) — constraints, validations, and what is allowed and why

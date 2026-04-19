# Use Cases — Flask Web Framework

---

## Use Case 1: Developer Builds a Blog Application

**Context:** A developer is building a simple content publishing platform where writers can register, log in, create posts, and readers can browse posts.

| | |
|---|---|
| **Actor** | Web developer / software engineer |
| **Goal** | Deliver a working blog with user accounts and post management |
| **Steps** | 1. Create Flask application and configure secret key and database. 2. Register authentication blueprint handling `/auth/register` and `/auth/login`. 3. Register blog blueprint handling `/`, `/create`, `/<id>/update`, `/<id>/delete`. 4. Apply `login_required` decorator to create/update/delete routes. 5. Write templates for each page. 6. Run `flask init-db` to create database tables. 7. Launch with `flask run`. |
| **Expected outcome** | Writers can register accounts, log in, create and manage their own posts; readers can browse all posts without logging in |

---

## Use Case 2: API Developer Exposes a Data Service

**Context:** A backend team needs to provide product data to a mobile app and a third-party partner via a JSON API.

| | |
|---|---|
| **Actor** | Backend API developer |
| **Goal** | Serve structured JSON data in response to HTTP requests |
| **Steps** | 1. Create Flask application with JSON-focused routes. 2. Define routes like `/api/products`, `/api/products/<id>`. 3. Return Python dictionaries from view functions — Flask converts these to JSON automatically. 4. Use HTTP status codes to signal success (200), not found (404), or errors (400, 500). 5. Add authentication via headers or tokens. |
| **Expected outcome** | Mobile app and partner can call well-defined endpoints and receive predictable, structured data |

---

## Use Case 3: Team Organises a Large Application with Blueprints

**Context:** A growing e-commerce company has a single Flask app file that has become too large for the team to manage. Multiple developers are committing conflicts to the same file.

| | |
|---|---|
| **Actor** | Team lead / senior developer |
| **Goal** | Split the monolith into manageable feature areas without disrupting the running application |
| **Steps** | 1. Identify feature boundaries: authentication, product catalog, shopping cart, admin panel. 2. Create a Blueprint for each. 3. Move routes, templates, and static files into their respective blueprints. 4. Register all blueprints with the main Flask application during startup. 5. Each developer now owns one or more blueprints without file-level conflicts. |
| **Expected outcome** | Four developers work in parallel on separate blueprints; merges are clean; the application behaves identically to before |

---

## Use Case 4: Developer Configures the Application for Multiple Environments

**Context:** A startup needs its application to run in development (on developer laptops), staging (for QA), and production (for customers) with different settings for each.

| | |
|---|---|
| **Actor** | Developer / DevOps engineer |
| **Goal** | Same code, different safe configurations per environment |
| **Steps** | 1. Create separate config files or objects for development, staging, and production. 2. Development config: `DEBUG=True`, weak secret key, local database. 3. Production config: `DEBUG=False`, 64-character random secret key, production database URL loaded from environment variable. 4. Application selects config based on `FLASK_ENV` or similar environment variable at startup. |
| **Expected outcome** | Developers get helpful error pages and hot-reload; production users never see debug information; secrets are never in source code |

---

## Use Case 5: Developer Adds Background Task Processing

**Context:** A user triggers an action (e.g., "generate monthly report") that takes 45 seconds. Keeping the web request open that long would time out the browser and block the web server.

| | |
|---|---|
| **Actor** | Application developer |
| **Goal** | Accept the user's request immediately and process it asynchronously |
| **Steps** | 1. Integrate Celery task queue with Flask application using the app factory pattern. 2. Define long-running operations as Celery tasks (e.g., `process` task). 3. View function submits the task to the queue and immediately returns "Your report is being generated." 4. Celery worker processes the task in the background, updating progress state. 5. User can poll a status endpoint to check when complete. |
| **Expected outcome** | Web request completes in under a second; report is ready minutes later; no browser timeout; other users unaffected |

---

## Edge Cases

| Situation | Why It Is Unusual | How Flask Handles It |
|---|---|---|
| Multiple Flask apps in one process | Typically only one app runs per process | Flask supports an application dispatcher pattern; each app is mounted at a URL prefix |
| Async view functions | Most Flask code is synchronous | Flask supports `async def` view functions with the optional `asgiref` dependency |
| Blueprint with no URL prefix | Blueprints often have a prefix, but it's not required | Routes are registered at the root level; potential for clashes with other blueprints |
| Form submission with no Content-Type header | Unusual client behaviour | `request.form` will be empty; developer must validate and handle gracefully |
| Session cookie exceeds 4 KB | Storing too much data in the session | Cookie is silently truncated; user appears logged out or loses session data |
| Static file served from a blueprint | Each blueprint can have its own static folder | Flask resolves which static folder to use based on the blueprint name prefix |

---

## Common Misunderstandings

| Misunderstanding | Reality |
|---|---|
| "Flask handles the database for me" | Flask has no built-in database; developers choose their own (SQLite, PostgreSQL, etc.) and connect it themselves or via extensions |
| "Blueprint registration is optional for small apps" | Technically true, but skipping blueprints from the start makes future growth painful |
| "The `flask run` server is suitable for production" | Flask's built-in server is for development only; production requires Gunicorn, uWSGI, or similar |
| "Sessions are stored on the server" | By default, Flask sessions are stored in the browser cookie (client-side), not in a database |
| "Any config key I set will be picked up" | Only uppercase keys are loaded from config files — a common source of silent misconfiguration |

---

**What to read next:** [05-glossary.md](05-glossary.md) — code names mapped to business meaning, acronyms defined

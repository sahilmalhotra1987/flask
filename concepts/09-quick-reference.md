# Quick Reference — Flask Web Framework

---

## Entities

| Entity | Definition |
|---|---|
| Flask Application | The central object that owns all routes, configuration, and extensions for the web product |
| Route / URL Rule | A declared address pattern and the function that handles requests to that address |
| Blueprint | A self-contained feature module with its own routes, templates, and CLI commands |
| Request | All data the visitor sent: URL, form fields, JSON, cookies, headers, uploaded files |
| Response | Everything the server sends back: HTML, JSON, status code, headers, cookies |
| Session | A per-visitor memory stored in a signed browser cookie; persists across page visits |
| Configuration | Named settings that control application behaviour (secret key, debug mode, limits) |
| Template | An HTML file with placeholders that are filled with real data at render time |
| View Function | The Python function assigned to a route that produces the response |
| Application Context | The active scope holding app-level state (`g`) during request processing |
| Request Context | The temporary scope holding `request` and `session` during one HTTP interaction |
| Signal | A named lifecycle event that extensions and custom code can subscribe to |
| Flash Message | A one-time notification stored in the session and shown on the next page load |
| Error Handler | A function registered to produce friendly responses to specific HTTP error codes |

---

## Key Rules

| Rule | Constraint |
|---|---|
| Secret key required | `SECRET_KEY` must be set and kept private; without it sessions cannot be verified |
| Debug off in production | `DEBUG` must be `False` in production; debug mode exposes source code to the internet |
| Uppercase config keys only | Only ALL-CAPS keys are loaded from config files; lowercase keys are silently ignored |
| Routes must be unique | No two routes may have identical URL patterns; only one will be served |
| View must return a response | Every route handler must return a value; returning `None` causes a server error |
| Unique usernames | No two users may share a username; the database enforces this |
| Passwords hashed, never plain | Passwords are stored as one-way hashes only; plain text is never stored |
| Session size limit | Session cookie data must fit within ~4 KB; excess data is silently lost |
| Authors own their content | Only the author of a post may edit or delete it; others receive a 403 error |
| Login required for protected actions | Routes decorated with `login_required` redirect unauthenticated visitors to login |
| Upload size cap | `MAX_CONTENT_LENGTH` limits upload size; oversized requests are rejected |
| Templates auto-escape HTML | User input rendered in templates is HTML-escaped by default to prevent XSS attacks |
| Blueprint names unique | Two blueprints with the same name cannot be registered in the same application |

---

## Flows

| Flow | Trigger → Outcome |
|---|---|
| Request-Response Cycle | Visitor accesses a URL → Flask matches route, runs view, returns HTML/JSON/redirect |
| User Registration | Visitor submits registration form → Username validated, password hashed, account created, redirect to login |
| User Login | Visitor submits credentials → Password verified, user ID stored in session, redirect to home |
| Protected Page Access | Visitor requests a login-required page → `g.user` checked; authorised users proceed, others redirected to login |
| Content Creation | Logged-in user submits a form → Data validated, linked to user ID, saved to database, redirect to list |
| Application Startup | `flask run` or WSGI server starts → App created, config loaded, blueprints registered, server ready |
| Background Task | View submits long-running task to queue → Immediate response to visitor; worker processes task asynchronously |

---

## Top Terms

| Term | Meaning |
|---|---|
| Blueprint | Feature module grouping related routes and templates |
| `g` | Per-request scratchpad object (holds current user, database connection, etc.) |
| `request` | The visitor's incoming message (form data, JSON, headers) |
| `session` | The visitor's signed identity cookie memory |
| `url_for` | Function that generates the correct URL for a named route |
| `render_template` | Function that fills a Jinja HTML template with data and returns it |
| `SECRET_KEY` | The private signing key for sessions; must be random and secret |
| `DEBUG` | Development toggle; must be `False` in production |
| WSGI | The interface between Python web apps and production web servers |
| Endpoint | The logical name of a route, used to build URLs |
| Scaffold | The shared base providing route registration and template lookup |
| Sansio | IO-free core logic reusable by alternative implementations |
| Flash | One-time notification shown on the next page load |
| Teardown | Cleanup code that runs at the end of every request |

---

## Who Uses This

| Role | Purpose |
|---|---|
| Junior Developer | Building routes, views, and templates for a web application |
| Senior / Lead Developer | Designing blueprint structure, application factory, environment configuration |
| DevOps Engineer | Deploying Flask behind Gunicorn/Nginx, managing secrets via environment variables |
| API Developer | Exposing JSON endpoints for mobile apps or partner integrations |
| Open Source Contributor | Reading source, fixing bugs, writing docs, reviewing pull requests |
| End User / Visitor | Using the web application built on Flask (never interacts with Flask directly) |

---

**What to read next:** [00-business-overview.md](00-business-overview.md) — start here for the full picture

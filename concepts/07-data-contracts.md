# Data Contracts — Flask Web Framework

This document explains what data flows into and out of Flask in business terms — what each piece of data means in the real world, where it comes from, and what it enables.

---

## Inputs to Flask

| Data Name | Business Meaning | Source | Required / Optional |
|---|---|---|---|
| HTTP Request | A visitor's complete interaction attempt: the URL they visited, what they typed, and metadata about their browser | Browser or API client | Required (every interaction starts here) |
| URL / Path | The specific address the visitor is trying to reach (e.g., `/products/42`) | Browser address bar or API call | Required |
| HTTP Method | The type of action: viewing (GET), submitting (POST), updating (PUT/PATCH), or deleting (DELETE) | Browser or API client | Required |
| Form fields | Data typed into input boxes and submitted via a button click | Visitor filling an HTML form | Optional; depends on the page |
| JSON payload | Structured data sent by a mobile app, JavaScript, or API client | API consumer or browser JavaScript | Optional; used in API contexts |
| Cookies | Small pieces of data the browser sends back on every visit; contains the session identifier | Browser (originally set by Flask) | Optional; absent on first visit |
| Request headers | Metadata about the request: content type, authentication tokens, browser identity | Browser or API client | Optional; used by middleware and auth |
| Uploaded files | Documents, images, or other binary data submitted by the visitor | Visitor selecting a file in a form | Optional |
| Environment variables | Deployment-time configuration: secret key, database URL, debug flag | Server operating system / deployment platform | Required for production security |
| Configuration file | Settings loaded at startup: session lifetime, max upload size, feature flags | Developer-authored file or environment | Optional (defaults apply if absent) |

---

## Outputs from Flask

| Data Name | Business Meaning | Consumer | What Decision It Enables |
|---|---|---|---|
| HTTP Response | The complete reply to the visitor's request | Browser or API client | Determines what the visitor sees or receives |
| HTML page | A rendered web page with content | Visitor's browser | Visitor can read content, interact with forms, navigate |
| JSON data | Structured data in machine-readable format | Mobile app, JavaScript, or API partner | App or partner can display or process the data |
| Status code | A number indicating the outcome: 200 (success), 301/302 (redirect), 404 (not found), 500 (server error) | Browser or API client | Client knows whether to show success, follow a redirect, or display an error |
| Session cookie | A signed, browser-stored identifier that remembers the visitor's identity | Browser (stores it, sends it back on every request) | Visitor remains logged in across page visits |
| Flash message | A one-time notification stored briefly in the session | Next page the visitor loads | Visitor is informed of the outcome of their last action |
| Redirect header | An instruction to the browser to navigate to a different URL | Browser | User lands on the correct next page after an action |
| Static file | A served CSS, image, or JavaScript file | Browser | Page is styled and interactive |
| CLI output | Text printed to the terminal during management commands | Developer or DevOps engineer | Confirms that database initialisation, migration, or other tasks completed |
| Log entries | Records of requests, errors, and application events | Log aggregation systems, DevOps teams | Enables monitoring, debugging, and audit trails |
| Signals | Internal event notifications at key lifecycle moments | Extensions, monitoring code, or other application code | Allows plugins and custom code to react to events without modifying Flask itself |

---

## Key Transformations (Input → Output, in Business Terms)

### Visitor identity management
Raw browser cookies → Flask validates the signature → Session is read → `g.user` is populated → The view function knows who the visitor is → Personalised response is generated.

Flask transforms an unverified browser cookie into a trusted identity by checking the cryptographic signature against the `SECRET_KEY`. If the signature doesn't match (tampering detected), the session is treated as empty.

### Form submission processing
Raw form fields from the visitor → Flask parses them into a structured dictionary → View function reads and validates → Business logic runs (save to database, send email) → A redirect or error response is sent back.

The key transformation is from unstructured text (what the browser sent) to validated, typed business data (what the application can act on safely).

### Template rendering
A template file (HTML with placeholders) + Python data objects → Jinja replaces placeholders with real values → Finished HTML page.

This separates the presentation layer (what the page looks like) from the business data (what it shows), allowing designers and developers to work independently.

### Password lifecycle
Plain-text password entered by visitor → One-way hash generated by Werkzeug → Only the hash is stored in the database.

On login, the supplied password is hashed and the hashes are compared — the original password is never stored or re-created. This means even if the database is compromised, visitor passwords are not directly exposed.

### URL resolution
Incoming URL path → Flask URL map consulted → Route matched → URL variables extracted → View function called with those variables.

The transformation converts a bare URL string (e.g., `/products/42`) into a structured function call with typed arguments (e.g., `product_detail(id=42)`).

---

## External Systems and Integration Points

| External System | Role | Data Direction | What Flask Does With It |
|---|---|---|---|
| Browser (visitor) | Primary client | Bidirectional | Receives requests; sends back pages and cookies |
| Database (SQLite, PostgreSQL, etc.) | Persistence layer | Bidirectional | Stores and retrieves users, posts, and other business data |
| Web server (Gunicorn, Nginx, uWSGI) | Production traffic handler | Bidirectional via WSGI | Forwards HTTP requests to Flask; receives responses back |
| Celery (task queue) | Async job processor | Outbound from Flask | View functions submit tasks; workers process them independently |
| Jinja (template engine) | Page generator | Used internally | Flask calls Jinja to render templates with application data |
| Werkzeug (HTTP toolkit) | HTTP parsing library | Used internally | Provides Request/Response parsing; Flask wraps its output |
| itsdangerous (signing library) | Cryptographic signer | Used internally | Signs and verifies session cookies |
| blinker (signals library) | Event system | Used internally | Broadcasts lifecycle signals that extensions subscribe to |

---

**What to read next:** [08-domain-decisions.md](08-domain-decisions.md) — why concepts are modeled this way and business trade-offs

# Business Rules — Flask Web Framework

This document captures every major constraint enforced by Flask — what is required, what is forbidden, and why each rule exists.

---

## Rules Governing the Flask Application

| Rule Name | What It Constrains | Constraint | Business Reason | Consequence of Violation |
|---|---|---|---|---|
| Secret Key Required for Sessions | Application | `SECRET_KEY` must be set and kept private | Sessions use cryptographic signatures; without a key, they cannot be verified | Anyone can forge a session cookie and impersonate any user |
| Uppercase Config Keys Only | Configuration | Only ALL-CAPS keys are loaded from config files | Prevents accidental inclusion of local/temporary lowercase variables | Lowercase settings silently ignored; app behaves with defaults rather than intended values |
| Debug Mode Forbidden in Production | Application | `DEBUG` must be `False` in production | Debug mode exposes source code, environment variables, and interactive debugger to the internet | Serious security breach; attackers can execute arbitrary code on the server |
| Single Application per Process (typical) | Application | One Flask app instance typically governs one web process | Avoids split URL maps and configuration conflicts | Routes may not be registered; configuration may not apply |

---

## Rules Governing Routes / URL Rules

| Rule Name | What It Constrains | Constraint | Business Reason | Consequence of Violation |
|---|---|---|---|---|
| Route Patterns Must Be Unique | URL Rules | No two active routes may have identical URL patterns | Every URL must map to exactly one handler | Only one of the conflicting routes is served; the other is silently ignored |
| HTTP Method Declaration | URL Rules | A route only handles the methods it explicitly declares (default: GET) | Prevents accidental processing of form submissions on read-only endpoints | POST requests to a GET-only route return "405 Method Not Allowed" |
| View Function Must Return a Response | View Functions | Every route's handler must return a value Flask can convert to an HTTP response | The HTTP protocol requires a response to every request | Flask raises a server error (500) if a view returns None |
| Endpoint Names Must Be Unique Per Application | URL Rules | Each route's logical name must be unique within the app (or blueprint namespace) | URL building depends on unique endpoint names | URL generation fails with a `BuildError` at runtime |

---

## Rules Governing Authentication and Sessions

| Rule Name | What It Constrains | Constraint | Business Reason | Consequence of Violation |
|---|---|---|---|---|
| Username Must Be Unique | User entity | No two users may share the same username | Usernames are the lookup key for authentication | Login becomes ambiguous; one user's actions may be attributed to another |
| Password Must Be Hashed Before Storage | User entity | Passwords are never stored in plain text; they are one-way hashed | If the database is compromised, plain passwords are immediately usable for attacks | Password breach exposes all user accounts on this and other services |
| Session Cookie Size Limit | Session | Signed session data must fit in a browser cookie (~4 KB) | Browsers enforce a hard limit on cookie size | Oversized sessions silently fail; user appears logged out or data is lost |
| Login Required Before Protected Actions | Access Control | Pages and actions marked `login_required` redirect unauthenticated visitors to login | Business and privacy reasons; only owners or authorised users should act | Unauthenticated visitors can create, edit, or delete content they do not own |
| Only Authors May Edit or Delete Their Posts | Ownership | A user attempting to edit/delete content they did not author receives a 403 error | Preserves content ownership and trust | Any logged-in user could destroy another user's content |

---

## Rules Governing Configuration Loading

| Rule Name | What It Constrains | Constraint | Business Reason | Consequence of Violation |
|---|---|---|---|---|
| Environment Separation | Config | Development, staging, and production must use different configurations | Production must never run with debug settings or shared secret keys | Security vulnerabilities, incorrect behaviour in live environment |
| Config Loaded Before First Request | Config | All configuration must be applied during application setup, before any request is handled | Routes and extensions depend on configuration being present at startup | Extensions may fail to initialise; routes may behave incorrectly |

---

## Rules Governing Blueprint Registration

| Rule Name | What It Constrains | Constraint | Business Reason | Consequence of Violation |
|---|---|---|---|---|
| Blueprints Must Be Registered Before Serving | Blueprints | A blueprint's routes are only active after it is registered with the application | The URL map is built at startup; routes added after startup are ignored | Blueprint routes return 404 |
| Blueprint Names Must Be Unique | Blueprints | No two blueprints registered with the same app may share a name | Blueprint name is used as a namespace for its endpoints | Endpoint name collisions; URL building fails |

---

## Rules Governing Request Handling

| Rule Name | What It Constrains | Constraint | Business Reason | Consequence of Violation |
|---|---|---|---|---|
| Request Context Required | Request/Session Access | `request` and `session` objects are only accessible during an active request | These objects are per-request; accessing them outside a request is meaningless | Runtime error: "Working outside of request context" |
| Maximum Upload Size | File Uploads | `MAX_CONTENT_LENGTH` caps the size of uploaded data | Prevents storage exhaustion and denial-of-service attacks via large file uploads | Oversized requests are rejected with a "413 Request Entity Too Large" error |

---

## Rules Governing Templates

| Rule Name | What It Constrains | Constraint | Business Reason | Consequence of Violation |
|---|---|---|---|---|
| Template Autoescaping | HTML Output | HTML special characters in template variables are automatically escaped | Prevents Cross-Site Scripting (XSS) attacks where user input is rendered as executable HTML | Malicious users can inject scripts that run in other visitors' browsers |
| Template Not Found | Templates | Flask raises an error if a template file does not exist | Prevents silent failures where missing templates produce blank pages | 500 "Internal Server Error" served to visitors |

---

**What to read next:** [04-use-cases.md](04-use-cases.md) — who uses this, main scenarios, and edge cases in business terms

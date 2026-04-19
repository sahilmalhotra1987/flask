# Domain Decisions — Flask Web Framework

This document explains the key design choices Flask makes — why the domain is modeled the way it is, what trade-offs were accepted, and what assumptions underpin those choices.

---

## Decision 1: No Enforced Project Structure ("Micro-framework" Philosophy)

| | |
|---|---|
| **Decision** | Flask provides no mandatory folder layout, no required database layer, and no built-in admin interface |
| **Alternatives considered** | Full-stack frameworks like Django that prescribe a specific project structure, ORM, and authentication system |
| **Reason chosen** | Developers need the freedom to choose their own database, authentication approach, and project organisation; a smaller framework is easier to learn, easier to replace components in, and easier to understand when something goes wrong |
| **Business implication** | A team using Flask owns more architectural decisions. This is an advantage for experienced teams building unusual applications, but a disadvantage for teams who need rapid delivery of standard features (user management, admin panels) without custom work |

---

## Decision 2: Client-Side Sessions (Browser Cookie Storage)

| | |
|---|---|
| **Decision** | By default, Flask stores sessions in signed browser cookies rather than in a server-side database |
| **Alternatives considered** | Server-side session storage (database, Redis, Memcached) where only a session ID is in the cookie |
| **Reason chosen** | Client-side sessions require no server infrastructure — no session database to manage, no session expiry cleanup jobs, and no server state that prevents horizontal scaling. Any server in a cluster can read the session cookie because all servers share the `SECRET_KEY`. |
| **Business implication** | Sessions are limited to ~4 KB. Storing a shopping cart with 100 items or user preferences is impractical. Applications requiring large sessions must add a server-side session extension (e.g., Flask-Session). The trade-off is simplicity and scalability vs. storage capacity. |

---

## Decision 3: Blueprints as the Unit of Application Modularity

| | |
|---|---|
| **Decision** | The Blueprint is Flask's primary tool for organising code into reusable, namespaced feature modules |
| **Alternatives considered** | Python packages without any Flask-specific abstraction; sub-applications mounted via WSGI dispatching |
| **Reason chosen** | Blueprints integrate cleanly with Flask's URL building, template loading, and CLI — they feel like "mini apps" that compose naturally, rather than separate processes that must communicate over the network |
| **Business implication** | Large teams can divide feature ownership cleanly. However, blueprints share the same application instance — a failure in one blueprint can affect others. True isolation requires separate processes (microservices), which Flask does not enforce. |

---

## Decision 4: Sansio Layer for Alternative Implementations

| | |
|---|---|
| **Decision** | Core application logic (URL routing, blueprint registration, config management) lives in a `sansio/` module that contains no IO operations and does not use Flask's request globals |
| **Alternatives considered** | Keeping all logic in the main Flask classes without this separation |
| **Reason chosen** | Allows frameworks like Quart (an async Flask-compatible framework) to reuse Flask's routing and blueprint logic without inheriting its synchronous IO model |
| **Business implication** | Flask can evolve its async support without rewriting its routing logic. The ecosystem benefits: extensions written against the sansio layer work across Flask and Quart. The trade-off is added complexity in the codebase that confuses contributors who don't understand the separation. |

---

## Decision 5: Signals via the `blinker` Library (Optional)

| | |
|---|---|
| **Decision** | Flask exposes lifecycle events (request started, request finished, template rendered, etc.) via named signals using the `blinker` library |
| **Alternatives considered** | Callback registries built into Flask; hooks only (before/after request functions) |
| **Reason chosen** | Signals decouple extensions and monitoring code from Flask internals — an extension can subscribe to `request_finished` without Flask needing to know about the extension at all |
| **Business implication** | Extensions like Flask-DebugToolbar, monitoring agents, and audit loggers work without modifying Flask. The downside: signals add overhead; for performance-critical applications, before/after request hooks are faster. Flask makes signals available but does not require their use. |

---

## Decision 6: Debug Mode as a Configuration Toggle (Not a Build Variant)

| | |
|---|---|
| **Decision** | Debug mode is controlled by the `DEBUG` configuration key at runtime, not by building separate debug/release binaries |
| **Alternatives considered** | Separate "debug build" and "release build" deployment artifacts |
| **Reason chosen** | Python is an interpreted language; the same code runs in all environments. Debug mode toggles behaviours (interactive debugger, auto-reload, verbose errors) without changing the code itself. |
| **Business implication** | The simplicity that makes Flask easy to develop with is also its biggest production risk: an accidental `DEBUG=True` in a live environment exposes the interactive debugger to any internet user — a critical security vulnerability. Good deployment practices (environment variables, config audits) mitigate this, but the risk is real and has affected real applications. |

---

## Decision 7: Werkzeug as the HTTP Foundation

| | |
|---|---|
| **Decision** | Flask delegates all HTTP-level work (request parsing, response formatting, routing primitives, file serving) to the Werkzeug library |
| **Alternatives considered** | Building HTTP handling directly into Flask; using a different HTTP toolkit |
| **Reason chosen** | Werkzeug is a mature, well-tested HTTP library from the same team (Pallets). Separation keeps Flask focused on the developer experience layer while Werkzeug handles the low-level HTTP correctness. |
| **Business implication** | Flask and Werkzeug version compatibility must be maintained. When Werkzeug makes breaking changes, Flask must update in lockstep. Applications benefit from Werkzeug's robustness (proper handling of edge cases in HTTP parsing, secure file serving, URL encoding) without Flask reinventing it. |

---

## Assumptions Table

| Assumption | What Breaks If It's Wrong | How to Detect It Breaking |
|---|---|---|
| `SECRET_KEY` is truly secret and random | Session cookies can be forged; users can impersonate each other | Audit git history and environment variable access; rotate the key if exposure is suspected |
| Sessions contain only small amounts of data (< 4 KB) | Sessions silently truncate; users appear logged out unexpectedly | Monitor "user logged out unexpectedly" support tickets; measure session cookie size |
| Only one Flask application runs per Python process (usual case) | URL maps and configurations can interfere with each other | Unexpected 404 errors; routes from one app appearing in another |
| All blueprints are registered before the first request | Routes added after the first request are ignored | 404 errors on routes that are defined in code; fixed by moving registration to startup |
| The production server enforces HTTPS | Session cookies are transmitted in plain text and can be intercepted (session hijacking) | Check `SECURE` flag on cookies; confirm HTTPS redirects in Nginx/load balancer config |
| Templates are trusted code authored by developers | Disabling autoescaping in a template that renders user input opens XSS vulnerabilities | Code review templates that use `{{ value | safe }}`; security audit user-facing templates |

---

**What to read next:** [09-quick-reference.md](09-quick-reference.md) — concept cheat sheet: entities, rules, flows as lookup tables

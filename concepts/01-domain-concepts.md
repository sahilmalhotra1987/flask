# Domain Concepts — Flask Web Framework

---

## Part 1 — The Big Picture

Every website or API on the internet receives incoming requests (someone visits a URL) and must return a response (the page they see, the data they get). Without a framework, every developer would have to solve the same low-level problems repeatedly: how to parse URLs, how to know which piece of code should handle which address, how to remember a logged-in user across multiple page visits.

Flask exists to solve these problems once, well, so every developer who uses it can focus on their actual product instead of the plumbing.

**Core questions Flask helps answer:**

| Question | Tool Flask Provides | Output |
|---|---|---|
| Which code handles which URL? | Route and URL rule | The right function is called for each address |
| What did the visitor send? | Request object | Parsed form data, JSON, cookies, headers |
| What should the visitor see? | Template rendering | A finished HTML page or JSON response |
| Who is this visitor across pages? | Session | A persistent identity per browser visit |
| How are features kept separate? | Blueprint | Independently manageable feature sections |

**Entity summary:**

| Entity | Plain-English meaning |
|---|---|
| Flask Application | The central web app that owns all routes and settings |
| Route / URL Rule | A declared address pattern and the code that handles it |
| Request | Everything the visitor sent to the server |
| Response | Everything the server sends back to the visitor |
| Blueprint | A self-contained module grouping related routes and logic |
| Session | A secure, per-visitor memory that persists across page visits |
| Configuration | Named settings that control application behaviour |
| Context | The active environment available while handling one request |
| Template | An HTML document with placeholders filled by the application |
| Signal | A notification broadcast when key framework events occur |

---

## Part 2 — Entity Deep Dives

### Flask Application (the `Flask` object)

**What It Is**

The Flask Application is the single central registry for an entire web product. Every route, configuration value, template loader, error handler, and extension registers itself with this object. It is the first thing created when building a Flask application, and it is the object that a production web server hands HTTP requests to.

**What Problem It Solves**

Without a central registry, every piece of the application would have to know about every other piece — routes would need to find templates, templates would need to find configuration, and deployers would need to wire all of this together manually. The Flask Application object is the hub that makes all these parts aware of each other automatically.

**Key Attributes**

| Attribute | Business Meaning |
|---|---|
| Name / import name | Identifies where the app lives on disk; used to find templates and static files |
| Configuration dictionary | All settings (secret keys, database URLs, debug mode) in one place |
| URL map | The complete list of all declared route patterns |
| Debug mode | Whether the app shows detailed error pages (development only) |
| Secret key | A password used to sign session cookies so they can't be forged |

**Real-World Worked Example**

> **Scenario:** A developer at a small e-commerce company creates `app = Flask(__name__)`. They register routes for `/products`, `/cart`, and `/checkout`. When the company's web server receives a request for `https://store.example.com/cart`, it calls the Flask Application's request handler, which looks up `/cart` in the URL map, finds the cart view function, runs it, and returns the shopping cart HTML to the visitor's browser — all within a fraction of a second.

**Common Mistakes**

1. Leaving `DEBUG = True` in production — this exposes internal code and stack traces to any visitor, creating a severe security hole.
2. Not setting `SECRET_KEY` — without it, sessions are unsigned and any visitor can forge their own session data, bypassing authentication.
3. Creating multiple Flask application objects when one is intended — this splits the URL map and configuration in unexpected ways.
4. Hardcoding configuration values inside the application definition instead of loading from environment variables — makes the app impossible to deploy in different environments without code changes.

---

### Route / URL Rule

**What It Is**

A route is a declared contract that says: "When a visitor arrives at this URL pattern, run this specific piece of code." URL patterns can include variable parts (such as a product ID embedded in the address). The collection of all routes is called the URL map, and Flask consults it for every incoming request.

**What Problem It Solves**

Without routes, the application would have no way to know which of its many functions should respond to which web address. Routes are the traffic-direction system of a web application — without them, every request would hit the same code, or no code at all.

**Key Attributes**

| Attribute | Business Meaning |
|---|---|
| URL pattern | The address template, e.g. `/products/<id>` |
| HTTP methods | Which request types are accepted: GET (viewing), POST (submitting), etc. |
| Endpoint name | A logical name used internally to generate URLs pointing to this route |
| View function | The piece of code that runs and produces the response |

**Real-World Worked Example**

> **Scenario:** An online news site declares a route for `/articles/<int:article_id>`. When a reader visits `https://news.example.com/articles/4821`, Flask extracts `4821` as the article ID, passes it to the article view function, which fetches the article from the database and renders it. If someone visits a non-existent article ID like `9999`, the view function returns a 404 "Not Found" response.

**Common Mistakes**

1. Declaring two routes with the same URL pattern — Flask will only serve one; the other is silently ignored.
2. Forgetting to specify `methods=["POST"]` for form submission routes — the route will only accept GET requests and form submissions will fail.
3. Using route variable names that clash with Python keywords — causes confusing runtime errors.
4. Generating URLs by hand-writing strings like `"/articles/" + str(id)` instead of using Flask's URL builder — when routes change, hand-written strings break silently.

---

### Request

**What It Is**

The Request is a structured representation of everything a visitor sent to the server when they visited a URL. It contains the URL itself, any data submitted via forms or JSON payloads, cookies from the visitor's browser, authentication headers, uploaded files, and the visitor's IP address.

**What Problem It Solves**

Raw HTTP communication sends all of this information as plain text in a specific format. Without the Request object, a developer would have to parse that raw text manually for every interaction — an error-prone and time-consuming process. The Request object presents this information in a clean, accessible format.

**Key Attributes**

| Attribute | Business Meaning |
|---|---|
| Form data | Data submitted by the visitor through an HTML form |
| JSON body | Structured data sent by an API client or JavaScript code |
| Cookies | Small pieces of identity data stored in the visitor's browser |
| Headers | Metadata about the request (content type, auth tokens, etc.) |
| Method | The action type: GET means "give me data", POST means "process my submission" |
| Files | Documents or images uploaded by the visitor |

**Real-World Worked Example**

> **Scenario:** A visitor fills in a contact form with their name, email, and message, then clicks "Send." Flask's Request object captures `request.form["name"]`, `request.form["email"]`, and `request.form["message"]`. The contact view function reads these, validates them, sends an email, and redirects the visitor to a "thank you" page. If the visitor sent no data (just opened the page), `request.method` equals `"GET"` and the function shows the empty form instead.

**Common Mistakes**

1. Reading `request.form` when the client sent JSON — the data is in `request.json`, not `request.form`.
2. Trusting form data without validation — a malicious visitor can send any value they like in a form field.
3. Accessing the Request object outside a request handler — it only exists while Flask is actively handling a request.

---

### Response

**What It Is**

The Response is everything the application sends back to the visitor: the page content (HTML, JSON, plain text), status codes (200 = success, 404 = not found, 500 = error), and headers that instruct the browser how to handle the content. Every route must produce a response.

**What Problem It Solves**

A browser cannot display or act on raw Python data. The Response packages the application's output into the standard HTTP format that browsers and API clients understand.

**Key Attributes**

| Attribute | Business Meaning |
|---|---|
| Body / content | The actual HTML page, JSON data, or file content |
| Status code | A number indicating success (2xx), redirect (3xx), or failure (4xx/5xx) |
| Content type | Tells the browser whether to render HTML, display JSON, download a file, etc. |
| Headers | Instructions to the browser (caching rules, security policies, cookies to set) |

**Real-World Worked Example**

> **Scenario:** A mobile app calls `/api/products/42` to get product details. Flask looks up the product, packages it as `{"id": 42, "name": "Wireless Headphones", "price": 79.99}`, and sends back a Response with status `200 OK` and content type `application/json`. If the product ID does not exist, Flask sends back `404 Not Found` with an error message — the mobile app knows to show "Product not available" rather than crashing.

**Common Mistakes**

1. Forgetting to return a response from a view function — Flask raises an error.
2. Returning sensitive data in error responses — exposing stack traces or database details in 500 errors.
3. Not setting appropriate cache headers — browsers may cache stale data.

---

### Blueprint

**What It Is**

A Blueprint is a self-contained module that groups related routes, templates, and static files together under one organisational unit. It is like a mini-application that registers itself into the main Flask Application. A large web site might have blueprints for authentication, blog, product catalog, and admin panel — each developed and maintained independently.

**What Problem It Solves**

As applications grow, putting all routes and logic into one file becomes unmanageable. Blueprints allow a team to divide the application into feature areas that do not depend on each other during development, each with its own URL prefix, templates, and CLI commands.

**Key Attributes**

| Attribute | Business Meaning |
|---|---|
| Name | A unique label for this feature area |
| URL prefix | All routes in this blueprint share a common address prefix (e.g., `/auth`) |
| Template folder | Blueprint-specific HTML templates that don't conflict with other blueprints |
| Static folder | Blueprint-specific CSS, images, or scripts |

**Real-World Worked Example**

> **Scenario:** A startup builds a SaaS product with distinct areas: a marketing site, a user authentication area, and an admin dashboard. Each is implemented as a Blueprint — `marketing_bp` with no prefix, `auth_bp` with prefix `/auth`, and `admin_bp` with prefix `/admin`. Three developers work on these areas in parallel without interfering with each other's routes or templates. When deploying, the team can disable the admin blueprint entirely for the public-facing server.

**Common Mistakes**

1. Using the same blueprint name twice — the second registration silently overrides the first.
2. Accessing `current_app` during blueprint registration (before the app is created) — this fails because the app doesn't exist yet at registration time.
3. Hardcoding template paths without the blueprint name prefix — templates from different blueprints with the same filename conflict.

---

### Session

**What It Is**

A Session is a per-visitor memory that persists across multiple page visits within the same browser. When a user logs in, their identity is stored in the session. On every subsequent page visit, Flask retrieves the session and confirms who the user is — even though HTTP itself has no memory between requests.

**What Problem It Solves**

HTTP is stateless: each request is completely independent. Without sessions, a user would have to log in on every single page. Sessions solve this by storing a small, signed identifier in the visitor's browser cookie, which Flask reads and validates on every subsequent request.

**Key Attributes**

| Attribute | Business Meaning |
|---|---|
| User ID | Identifies the logged-in user across requests |
| Permanent flag | Whether the session survives browser restarts |
| Modified flag | Whether the session data changed during this request (triggers a cookie update) |
| Accessed flag | Whether the session was read (used for proper browser caching headers) |

**Real-World Worked Example**

> **Scenario:** A visitor logs into an online bank. Flask stores `session["user_id"] = 10042` in a cryptographically signed cookie. Every time this visitor loads any page of the bank site, Flask reads the cookie, verifies it hasn't been tampered with using the application's `SECRET_KEY`, looks up user 10042, and serves personalised content. When the visitor logs out, Flask clears the session — subsequent requests find no user ID and redirect to the login page.

**Common Mistakes**

1. Storing large amounts of data in the session — Flask sessions use browser cookies, which have a 4KB size limit. Large data (e.g., a shopping cart with 500 items) must be stored server-side.
2. Not setting `SECRET_KEY` — sessions become unsigned and any visitor can craft a cookie claiming to be any user.
3. Storing sensitive data (like passwords) directly in the session — sessions can be decoded (though not forged) if the secret key is known.

---

### Configuration

**What It Is**

Configuration is the set of named settings that control how the Flask Application behaves. Settings include the secret key for signing sessions, whether debug mode is active, how long sessions last, maximum file upload size, and any custom settings the application needs (database URLs, API keys, feature flags).

**What Problem It Solves**

Without configuration, an application would have its settings hardcoded — the same values whether running in development on a laptop or in production serving millions of users. Configuration externalises these settings so the same code can run in different environments without modification.

**Key Attributes**

| Setting | Business Meaning |
|---|---|
| `SECRET_KEY` | The master password for signing sessions and cookies; must be random and private |
| `DEBUG` | Whether to show detailed error pages; must be False in production |
| `PERMANENT_SESSION_LIFETIME` | How long a remembered login lasts (e.g., 30 days) |
| `MAX_CONTENT_LENGTH` | Maximum allowed file upload size |
| `TESTING` | Enables test-friendly behaviours (no error masking) |

**Real-World Worked Example**

> **Scenario:** A team runs three environments: development (on laptops), staging (pre-production server), and production. They set `DEBUG=True` and `SECRET_KEY="dev-only-key"` in a development config file, and load a completely different config from environment variables in production — one with a 64-character random `SECRET_KEY` and `DEBUG=False`. The same Flask application code runs in all three environments; only the configuration differs.

**Common Mistakes**

1. Committing `SECRET_KEY` values to version control — anyone who reads the repository can forge sessions.
2. Using `DEBUG=True` in production — exposes source code and environment variables to any visitor who triggers an error.
3. Only uppercase keys are loaded from config files — a lowercase `secret_key` in a config file is silently ignored.

---

## Part 3 — Entity Relationships

```
[Browser / API Client]
        |
        | HTTP Request
        v
[Flask Application] ----registers----> [URL Map (Route Rules)]
        |                                      |
        | dispatches to                        | matches
        v                                      v
[View Function / Blueprint View] <-----[Request Context]
        |                                      |
        | reads                                | contains
        v                                      v
[Request object]                        [Session object]
        |
        | produces
        v
[Response object] ----renders via----> [Template (Jinja)]
        |
        | returns to
        v
[Browser / API Client]
```

**Relationship narrative:**

When a browser sends a request, the Flask Application creates a Request Context — a temporary workspace containing the Request and Session for that single interaction. The URL Map matches the request's address to the correct route. The matched view function (which may belong to a Blueprint) reads from the Request, checks the Session for identity, performs its business logic, renders a Template if needed, and packages everything into a Response that travels back to the browser. The Session may be updated before the Response is sent, ensuring the visitor's state is preserved for their next visit.

**Cross-check discipline:** When tracing a bug, practitioners always verify: (1) does the URL rule match what they expect? (2) is the session correctly populated? (3) is the template receiving the right variables? These three checkpoints cover the majority of Flask application failures.

---

## Part 4 — Lifecycle of the Primary Entity: Request

| Stage | Description | Who Is Responsible | What Can Go Wrong |
|---|---|---|---|
| Arrival | HTTP data received from the network | Web server (Gunicorn, etc.) | Malformed requests, oversized payloads |
| Routing | URL matched against registered routes | Flask URL map | 404 if no route matches; 405 if wrong method |
| Context setup | Request and Session objects created | Flask framework | Missing SECRET_KEY breaks session loading |
| Before-request hooks | Optional checks run before main logic | Developer-defined hooks | Authentication checks that redirect or abort |
| View execution | The matched view function runs | Application developer | Business logic errors, database failures |
| Response building | Return value converted to a Response | Flask framework | Missing return value causes a server error |
| After-request hooks | Optional post-processing on the response | Developer-defined hooks | Headers added, response modified |
| Session save | Updated session written to the cookie | Flask framework | Session too large for cookie; expired signatures |
| Teardown | Cleanup (close DB connections, etc.) | Developer-defined hooks | Connection leaks if teardown errors |
| Delivery | Response sent to the browser | Web server | Network errors, timeouts |

Most errors occur during **view execution** (business logic) and **routing** (missing or mismatched routes).

---

## Part 5 — Expert Perspective

| Level | Behaviour |
|---|---|
| Newbie | Puts all routes in one file; hardcodes config values; never sets SECRET_KEY |
| Intermediate | Uses blueprints for separation; loads config from files; uses `login_required` decorators |
| Advanced | Uses application factories for testing; separates config per environment; handles errors gracefully |
| Expert | Designs blueprint boundaries around business domains; uses signals for cross-cutting concerns; validates all inputs before use; treats the session as untrusted input |

**Expert mindset:** Experienced Flask practitioners understand that Flask does not enforce any application structure — it enables it. The framework will happily let you write an unmaintainable tangle of routes in a single file. The discipline of blueprints, application factories, and environment-based configuration is not imposed by the framework; it is imposed by the practitioner who understands the long-term cost of not doing it.

**The expert's question that a beginner never asks:** "If every test shares the same application instance, how do I ensure test A's session data doesn't contaminate test B's results — and does my application factory pattern actually solve this?"

**What to read next:** [02-functional-flows.md](02-functional-flows.md) — business processes in plain English

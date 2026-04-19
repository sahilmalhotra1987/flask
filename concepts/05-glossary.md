# Glossary — Flask Web Framework

---

## Domain Terms

| Term | Definition | Example in context |
|---|---|---|
| Application context | The active environment that holds application-level state during request processing | The `g` object lives inside the application context |
| Application factory | A function that creates and configures a Flask application, rather than creating it at module level | `create_app()` returns a fully configured Flask instance |
| Blueprint | A self-contained grouping of routes, templates, and static files representing one feature area | An `auth` blueprint owns all login/logout/register routes |
| Before-request hook | A function that runs automatically before every request reaches the view | Loading the logged-in user from the session before each page view |
| After-request hook | A function that runs automatically after the view returns, before the response is sent | Adding security headers to every response |
| Cookie | A small piece of data stored in the visitor's browser and sent with every request to the site | The session cookie carries the signed user ID |
| Debug mode | A development-only setting that shows detailed error pages and auto-reloads on code changes | `DEBUG=True` in the development config |
| Endpoint | A logical name assigned to a route, used to build URLs that point to that route | The endpoint `auth.login` refers to the login page URL |
| Error handler | A function registered to handle specific HTTP error codes or exceptions | A 404 handler shows a friendly "Page not found" page |
| Flash message | A one-time notification stored in the session and displayed on the next page load | "Login failed: incorrect password" displayed after a failed login attempt |
| Form data | Key-value pairs submitted by a visitor via an HTML form | `username=alice&password=hunter2` submitted at login |
| HTTP method | The type of action a request represents | GET = "give me data", POST = "process my input" |
| Instance folder | A special folder for files that are deployment-specific and not committed to version control | Storing a production config file or SQLite database in the instance folder |
| Jinja | The template language Flask uses to generate HTML pages | `{{ post.title }}` in a Jinja template becomes the actual title text |
| Redirect | An instruction to the visitor's browser to go to a different URL | After successful login, the server redirects to the home page |
| Request | All the data sent by a visitor when they access a URL | The submitted form, the URL, cookies, and headers |
| Request context | A temporary scope Flask creates for each incoming request | `request` and `session` are only accessible within a request context |
| Response | Everything the server sends back to the visitor in reply to their request | An HTML page, a JSON object, or a file download |
| Route | A declared mapping between a URL pattern and the code that handles it | `/products/<id>` routes to the `product_detail` view function |
| Scaffold | The shared base for Flask app and Blueprint — provides route registration, template lookup, etc. | Both `Flask` and `Blueprint` extend `Scaffold` |
| Secret key | A private string used to cryptographically sign session cookies | Must be a long random string; never committed to source control |
| Session | A per-visitor memory stored in a signed browser cookie that persists across page visits | The session stores `user_id` after login |
| Signal | A named event that Flask broadcasts at key lifecycle moments, to which other code can subscribe | `request_started` fires before any view function runs |
| Static files | Files served directly without processing — CSS stylesheets, images, JavaScript files | `style.css` in the static folder |
| Teardown | Cleanup logic that runs at the end of every request, even if an error occurred | Closing a database connection after the response is sent |
| Template | An HTML file with placeholder expressions that are replaced with real data at render time | `blog/index.html` is rendered with a list of posts |
| URL map | The complete registry of all route patterns known to the Flask application | Flask consults the URL map to match each incoming request |
| URL rule | One entry in the URL map: a pattern, the HTTP methods it accepts, and its endpoint name | `Rule("/login", methods=["GET", "POST"], endpoint="auth.login")` |
| View function | The Python function assigned to a route that produces the response | `def login(): ...` is the view function for the login route |
| WSGI | The standard interface between Python web applications and web servers | Gunicorn calls Flask via WSGI to pass HTTP requests and receive responses |

---

## Code → Business Mapping

| Code Name | Business Meaning | Notes |
|---|---|---|
| `Flask` | The web application itself | Central object; everything registers here |
| `Blueprint` | A feature module within the application | Owns routes, templates, CLI commands for one domain area |
| `g` | Per-request scratchpad | Holds data (like the current user) for the duration of one request |
| `request` | The visitor's incoming message | Contains form data, JSON, cookies, headers |
| `session` | The visitor's identity memory | Persists across page visits via signed cookie |
| `current_app` | The active Flask application | Available inside request handlers; used by blueprints to reach app config |
| `url_for` | Address generator | Builds the correct URL for a named endpoint; adapts to URL prefix changes automatically |
| `render_template` | Page builder | Takes a template name and variables; returns a finished HTML response |
| `redirect` | Page forwarder | Instructs the browser to navigate to a different URL |
| `abort` | Error thrower | Immediately stops request handling with an HTTP error code |
| `flash` | One-time notification sender | Stores a message in session to display on the next page |
| `login_required` | Access gate | Decorator that redirects unauthenticated visitors to the login page |
| `SECRET_KEY` | Session signing password | Must be secret and random; protects session integrity |
| `DEBUG` | Development mode toggle | Must be `False` in production |
| `PERMANENT_SESSION_LIFETIME` | "Remember me" duration | Controls how long a session stays valid |
| `MAX_CONTENT_LENGTH` | Upload size cap | Rejects requests larger than this number of bytes |
| `check_password_hash` | Password verifier | Compares supplied password against stored hash without revealing the hash |
| `generate_password_hash` | Password protector | Converts a plain password into a one-way hash for safe storage |

---

## Acronyms

| Acronym | Full Form | Plain-English Meaning |
|---|---|---|
| API | Application Programming Interface | A defined set of URLs that other programs call to exchange data |
| ASGI | Asynchronous Server Gateway Interface | The async counterpart to WSGI; allows Flask to handle async requests |
| CLI | Command-Line Interface | Commands you type in a terminal, like `flask run` or `flask init-db` |
| CRUD | Create, Read, Update, Delete | The four basic operations on any data record |
| CSS | Cascading Style Sheets | Files that control the visual appearance of web pages |
| HTTP | Hypertext Transfer Protocol | The standard communication protocol between browsers and web servers |
| HTML | Hypertext Markup Language | The format of web pages that browsers render visually |
| JSON | JavaScript Object Notation | A structured data format used by APIs to exchange information |
| SSL/TLS | Secure Sockets Layer / Transport Layer Security | Encryption for data in transit between browser and server (HTTPS) |
| URL | Uniform Resource Locator | A web address, like `https://example.com/products/42` |
| WSGI | Web Server Gateway Interface | The Python standard for connecting web applications to web servers |
| XSS | Cross-Site Scripting | A security attack where malicious scripts are injected into web pages |

---

**What to read next:** [06-stakeholder-guide.md](06-stakeholder-guide.md) — user roles, what each cares about, non-technical explanation

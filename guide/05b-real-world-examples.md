# Real-World Examples

Five scenarios traced from developer intent to HTTP response, using real Flask source paths.

---

## Example 1: JSON API Endpoint

**Developer wants:** A `GET /api/users/<id>` endpoint that returns JSON.

### Step-by-step trace

```
1. Developer writes:

   from flask import Flask, jsonify
   app = Flask(__name__)

   @app.route("/api/users/<int:user_id>")
   def get_user(user_id):
       user = {"id": user_id, "name": "Alice"}
       return jsonify(user)

2. At startup:
   → add_url_rule("/api/users/<int:user_id>", endpoint="get_user", ...)
   → werkzeug Rule added to app.url_map
   → app.view_functions["get_user"] = get_user

3. Request: GET /api/users/42

   WSGI environ → AppContext.from_environ(app, environ)
   url_adapter.match() → ("get_user", {"user_id": 42})
   preprocess_request() → no before_request hooks registered
   dispatch_request() → get_user(user_id=42)

4. Inside view:
   jsonify({"id": 42, "name": "Alice"})
   → json.dumps({"id": 42, "name": "Alice"})
   → Response(body=..., content_type="application/json")

5. finalize_request():
   make_response(response_obj) → returns as-is (already Response)
   after_request hooks: none
   session.save_session() → no session data, no cookie set
```

### Flow Diagram

```
GET /api/users/42
     │
     ▼
Flask.wsgi_app()
     │  AppContext created, _cv_app set
     ▼
url_adapter.match() → "get_user", {"user_id": 42}
     │
     ▼
get_user(user_id=42)
     │  jsonify({"id": 42, "name": "Alice"})
     ▼
Response(application/json, 200)
     │  after_request: none
     ▼
200 OK {"id": 42, "name": "Alice"}
```

**Patterns demonstrated:** Decorator Registration, Context Proxy (implicit — not needed here)

---

## Example 2: Login with Session

**Developer wants:** A `POST /auth/login` endpoint that authenticates a user and stores their ID in session.

### Step-by-step trace

```
1. Developer writes:

   from flask import Blueprint, request, session, redirect, url_for

   auth = Blueprint("auth", __name__, url_prefix="/auth")

   @auth.route("/login", methods=["POST"])
   def login():
       data = request.get_json()
       if data["password"] == "secret":
           session["user_id"] = data["username"]
           return {"status": "ok"}
       return {"error": "invalid"}, 401

2. app.register_blueprint(auth) merges /auth/login into url_map
   endpoint: "auth.login"

3. Request: POST /auth/login {"username": "alice", "password": "secret"}

   dispatch_request() → auth.login()
   request.get_json() → {"username": "alice", "password": "secret"}
   session["user_id"] = "alice"
     → session._modified = True (CallbackDict tracks changes)

4. finalize_request():
   process_response() called
   session_interface.save_session(app, session, response)
     → itsdangerous URLSafeTimedSerializer.dumps({"user_id": "alice"})
     → HMAC signed with SECRET_KEY
     → Set-Cookie: session=<signed-value>; HttpOnly; SameSite=Lax
```

### Flow Diagram

```
POST /auth/login
     │  body: {"username":"alice","password":"secret"}
     ▼
Blueprint "auth" → endpoint "auth.login"
     │
     ▼
request.get_json() → dict (via werkzeug Request)
     │  session["user_id"] = "alice" → session.modified = True
     ▼
{"status": "ok"} (200)
     │
     ▼
save_session() → itsdangerous signs session dict
     │
     ▼
Set-Cookie: session=<HMAC-signed>; HttpOnly
```

**Patterns demonstrated:** Blueprint Namespacing, Context Proxy (request + session), Decorator Registration

---

## Example 3: before_request Auth Guard

**Developer wants:** All routes under `/api` to require a bearer token, without repeating the check in every view.

### Step-by-step trace

```
1. Developer writes:

   api = Blueprint("api", __name__, url_prefix="/api")

   @api.before_request
   def require_token():
       token = request.headers.get("Authorization")
       if not token or not token.startswith("Bearer "):
           return {"error": "unauthorized"}, 401

   @api.route("/data")
   def get_data():
       return {"data": "secret"}

2. before_request_funcs["api"] = [require_token]

3. Request: GET /api/data (no Authorization header)

   full_dispatch_request(ctx)
   preprocess_request(ctx):
     for func in before_request_funcs[None]: (none)
     for func in before_request_funcs["api"]: require_token()
       → returns {"error": "unauthorized"}, 401  ← non-None!
     → preprocess_request returns this value
     → dispatch_request() is SKIPPED

4. finalize_request(ctx, {"error": ...}, from preprocess):
   make_response({"error": "unauthorized"}, 401)
   → Response(application/json, 401)
```

### Flow Diagram

```
GET /api/data (no token)
     │
     ▼
preprocess_request()
     │  before_request_funcs["api"] → require_token()
     │  returns {"error": "unauthorized"}, 401
     ▼
SHORT-CIRCUIT: dispatch_request() skipped
     │
     ▼
finalize_request({"error": "unauthorized"}, 401)
     │
     ▼
401 {"error": "unauthorized"}  (get_data never called)
```

**Patterns demonstrated:** Blueprint Namespacing, Context Proxy (request.headers), Hook chain short-circuit

---

## Example 4: Custom Error Handler with Template

**Developer wants:** A custom HTML 404 page instead of Werkzeug's default.

### Step-by-step trace

```
1. Developer writes:

   @app.errorhandler(404)
   def not_found(e):
       return render_template("404.html"), 404

   # templates/404.html:
   # <h1>Page Not Found</h1>

2. app._find_error_handler registers 404 → not_found

3. Request: GET /nonexistent

   url_adapter.match() raises NotFound (werkzeug)
   → ctx._request.routing_exception = NotFound
   dispatch_request():
     if req.routing_exception: raise_routing_exception(req) → raises NotFound

4. handle_user_exception(ctx, NotFound):
   isinstance(e, HTTPException) → handle_http_exception(ctx, e)
     _find_error_handler(e, blueprints) → not_found
     ensure_sync(not_found)(e)
       → render_template("404.html")
         → Jinja2 env looks up templates/404.html
         → renders HTML string
       → return (html_string, 404)

5. finalize_request(ctx, (html_string, 404)):
   make_response() → Response(html_string, 404, content_type="text/html")
```

### Flow Diagram

```
GET /nonexistent
     │
     ▼
url_adapter.match() → raises NotFound
     │
     ▼
handle_http_exception(ctx, NotFound)
     │  _find_error_handler → not_found()
     ▼
render_template("404.html")
     │  Jinja2 → templates/404.html
     ▼
404 <h1>Page Not Found</h1>
```

**Patterns demonstrated:** Error Handler Registration, Decorator Registration

---

## Example 5: Teardown for Database Connection

**Developer wants:** A SQLite connection opened on first use per request, then automatically closed after.

### Step-by-step trace

```
1. Developer writes:

   import sqlite3
   from flask import g

   def get_db():
       if "db" not in g:
           g.db = sqlite3.connect("app.db")
       return g.db

   @app.teardown_appcontext
   def close_db(exc):
       db = g.pop("db", None)
       if db is not None:
           db.close()

   @app.route("/users")
   def list_users():
       db = get_db()                    # opened lazily on first access
       rows = db.execute("SELECT * FROM users").fetchall()
       return jsonify([dict(r) for r in rows])

2. GET /users:

   dispatch_request() → list_users()
   get_db(): g.db not set → create sqlite3.connect() → store in g.db
   db.execute(...)

3. finalize_request() → response sent

4. ctx.pop():
   teardown_appcontext functions run:
     close_db(exc=None)
       g.pop("db") → sqlite3 connection
       db.close()   ← connection closed
   _cv_app reset

5. g is gone; next request starts fresh
```

### Flow Diagram

```
GET /users
     │
     ▼
list_users()
     │  get_db() → g.db not present → sqlite3.connect()
     │  db.execute("SELECT * FROM users")
     ▼
200 OK [{"id":1,...}]
     │
     ▼
ctx.pop()
     │  teardown_appcontext: close_db(exc=None)
     │  g.pop("db") → db.close()
     ▼
Connection closed. g is gone.
```

**Patterns demonstrated:** Context Proxy (g), Teardown/Resource Cleanup, Lazy initialization on g

---

## Cross-Example Summary Table

| Example | Entry | Patterns Used | Key Files Touched | Output |
|---|---|---|---|---|
| 1 - JSON API | `@app.route` | Decorator Registration | app.py, globals.py | 200 JSON |
| 2 - Login/Session | `@blueprint.route` | Blueprint, Proxy, Registration | blueprints.py, sessions.py, ctx.py | 200 + Set-Cookie |
| 3 - Auth Guard | `@blueprint.before_request` | Blueprint, Proxy, Hook chain | sansio/scaffold.py, app.py | 401 (short-circuit) |
| 4 - Custom 404 | `@app.errorhandler` | Error Handler | app.py, templating.py | 404 HTML |
| 5 - DB Teardown | `@app.teardown_appcontext` | Teardown, Context Proxy (g) | ctx.py, globals.py | conn closed |

## Pattern Coverage Table

| Pattern | Example 1 | Example 2 | Example 3 | Example 4 | Example 5 |
|---|---|---|---|---|---|
| Decorator Registration | YES | YES | YES | YES | YES |
| Context Proxy | | YES | YES | | YES |
| Blueprint Namespacing | | YES | YES | | |
| Error Handler | | | | YES | |
| Signal Subscription | | | | | |
| Teardown / Cleanup | | | | | YES |
| App Factory | | | | | |
| Class-Based View | | | | | |

**What to read next:** [06-key-mechanisms.md](06-key-mechanisms.md) — deep dive on the AppContext and ContextVar mechanism

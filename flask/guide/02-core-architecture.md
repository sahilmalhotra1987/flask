# Core Architecture: Routing, Contexts, and Request Handling

Flask's architecture revolves around three concepts:

1. **Routing (Werkzeug)**: Map URLs to Python functions
2. **Contexts (Flask)**: Store request/app state
3. **WSGI (Python standard)**: How web servers talk to apps

---

## Routing: URL → Function

Flask uses Werkzeug's URL routing engine:

```python
@app.route('/users/')                    # Match exact path
@app.route('/users/<int:user_id>')      # Extract integer
@app.route('/posts/<slug>')              # Extract string
@app.route('/search', methods=['POST'])  # Restrict HTTP method
def show_user(user_id=None):
    return f"User {user_id}"
```

### Route Registration

```
app.add_url_rule('/users', 'users', users_list)
# or (equivalent)
@app.route('/users')
def users_list():
    ...
```

### URL Building (Reverse Routing)

```python
url_for('users_list')                  # → '/users'
url_for('show_user', user_id=42)       # → '/users/42'
```

---

## Contexts: Request and Application

Flask uses **context locals** to store data without passing it through every function.

### App Context

```python
with app.app_context():
    # Inside: current_app is the Flask app
    current_app.config['DEBUG']          # ✓ Works
    
# Outside: current_app is not available
current_app.config['DEBUG']              # ✗ Error (no app context)
```

### Request Context

```python
@app.route('/hello')
def hello():
    # Inside a request: request, session, g are available
    username = request.args.get('name')   # ✓ Works
    session['color'] = 'blue'             # ✓ Works
    g.db = get_db()                       # ✓ Works
    
    return f"Hello {username}"

# Outside a request: request, session unavailable
request.path                              # ✗ Error (no request context)
```

### Global Objects (Proxies)

```python
from flask import current_app, request, session, g

# These are "lazy proxies"—they look up the current context
current_app    # → the Flask app (app context required)
request        # → the HTTP request (request context required)
session        # → encrypted cookie data (request context required)
g              # → request-scoped namespace (request context required)
```

**Example: Using `g` for request-scoped data**

```python
@app.before_request
def load_user():
    g.user = User.query.get(session.get('user_id'))

@app.route('/profile')
def profile():
    return f"Hello {g.user.name}"  # ✓ g.user available
```

---

## Request/Response Cycle

```
1. Web server (Gunicorn) receives HTTP request
   
2. Flask matches URL to route via Werkzeug routing
   
3. Request context is created (pushed to context stack)
   → request, session, g now available
   
4. @before_request hooks execute
   
5. Route function (view) executes
   
6. @after_request hooks execute
   
7. Response is sent to client
   
8. Request context is popped
   → request, session, g are no longer available
   
9. @teardown_request hooks execute (cleanup)
```

---

## Key Files

| File | Role |
|------|------|
| `app.py` | Flask class; routes, config, hooks |
| `ctx.py` | RequestContext, AppContext classes |
| `routing.py` | URL routing (wraps Werkzeug) |
| `wrappers.py` | Request, Response classes |
| `globals.py` | Lazy proxies (current_app, request, session, g) |
| `sessions.py` | Session cookie handling |

---

## Design Decisions to Understand

### Why Contexts?

Without contexts, you'd pass state through every function:

```python
# ❌ Without context (pain)
def hello(request, session, g, app):
    return f"Hello {g.user.name}"

# ✓ With context (clean)
def hello():
    return f"Hello {g.user.name}"
```

### Why Lazy Proxies?

Lazy proxies (`request`, `session`, `g`) allow you to import at module level but use in functions:

```python
# Import at top of file (no context yet—that's OK)
from flask import request

# Use inside route (context exists now)
@app.route('/hello')
def hello():
    name = request.args.get('name')  # Works!
```

### Thread-Safety

Each HTTP request runs in its own thread (or async task). Contexts are thread-local:

```python
# Thread 1 (request from user A)
g.user = User(name='Alice')

# Thread 2 (request from user B)
g.user = User(name='Bob')

# No collision! Each thread has its own g
```

---

**What to read next:** [03-system-mechanics.md](03-system-mechanics.md) — Request lifecycle and error modes

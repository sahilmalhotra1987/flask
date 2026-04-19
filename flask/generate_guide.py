#!/usr/bin/env python3
"""
Flask Repository Guide Generator
Generates all 13 comprehensive guide files for the Flask repository
"""

import os
from pathlib import Path


def create_guide_files(guide_dir):
    """Create all 13 guide markdown files in the guide directory."""

    # Ensure guide directory exists
    Path(guide_dir).mkdir(exist_ok=True)

    files = {
        "00-introduction.md": """# Flask: What It Is and Why It Matters

Flask is a lightweight WSGI web application framework written in Python. It's designed to make getting started quick and easy, with the ability to scale to complex applications.

## Fast Track ★

New to Flask? Read these 3 files for 70% understanding:

1. **[01-anatomy.md](01-anatomy.md)** — What is a Flask app made of?
2. **[02-core-architecture.md](02-core-architecture.md)** — How routing and contexts work
3. **[04-hands-on-guide.md](04-hands-on-guide.md)** — Build your first app (4 minutes)

---

## The Flask Ecosystem

```
Language: Python
Foundation: WSGI (Web Server Gateway Interface)
Dependencies: Werkzeug (router, request/response), Jinja2 (templates)
License: BSD 3-Clause
Repository: https://github.com/pallets/flask
Stability: Production-ready (v3.x stable)
Community: Official extension list: flask.palletsprojects.com/extensions
```

---

## Core Philosophy

| Principle | Example |
|-----------|---------|
| **Micro** | Core is ~4000 lines; compose via extensions |
| **Flexible** | No ORM, no auth—you choose SQLAlchemy, Flask-Login, etc. |
| **Pythonic** | Decorators for routing; context variables for state |
| **Explicit** | No magic; read the code to understand it |
| **Convention over Config** | App structure suggested, not enforced |

---

## Why Flask?

- **Low barrier to entry**: 10 lines of code = working web server
- **Rapid development**: Change code, refresh browser
- **Scalable**: Used by Pinterest, Twilio, Netflix (via extensions)
- **Testable**: Built-in test client; no external runner needed
- **Extensible**: 200+ community extensions on PyPI
- **Learning tool**: Small enough to read the entire source

---

## What Flask Handles (and Doesn't)

```
✓ Flask handles                 ✗ You add (or use extensions)
├─ Routing (URLs → functions)  ├─ Database ORM (Flask-SQLAlchemy)
├─ Request/response HTTP       ├─ User authentication (Flask-Login)
├─ Template rendering (Jinja)  ├─ Form validation (Flask-WTF)
├─ Session management          ├─ Admin panel (Flask-Admin)
├─ Static file serving         ├─ Background tasks (Celery)
├─ Error handling              ├─ API documentation (Flasgger)
├─ Development server          └─ Async support (Quart)
└─ Built-in CLI (flask run)
```

---

## Repository Structure at a Glance

```
flask/
├── src/flask/          # Core library code
│   ├── app.py          # Flask class (main entry point)
│   ├── ctx.py          # Request/app context management
│   ├── blueprints.py   # Blueprint (modular app) system
│   ├── routing.py      # URL routing
│   ├── templating.py   # Jinja integration
│   ├── sessions.py     # Session handling
│   ├── testing.py      # Client for testing
│   └── cli.py          # Command-line interface
├── tests/              # Test suite (~4000 test cases)
├── docs/               # Official documentation source
├── examples/           # 10+ working example projects
└── pyproject.toml      # Package metadata, dependencies
```

---

## Development vs. Production

```
Development                    Production
──────────────────────────────────────────────────
flask run (auto-reload)        gunicorn app:app
DEBUG=1                        DEBUG=0
SQLite in-memory               PostgreSQL/MySQL
Werkzeug server                Nginx → Gunicorn
Logs to console                Logs to file/syslog
Debugger enabled               Debugger disabled
CORS anywhere                  Strict CORS
```

---

## Common Misconceptions

| Myth | Reality |
|------|---------|
| "Flask is for toy projects" | Used in production by major companies |
| "Flask doesn't scale" | Twitter, Airbnb scale using Flask infrastructure |
| "You need an ORM" | SQLAlchemy is separate (but Flask-SQLAlchemy bridges it) |
| "Flask can't do async" | Async views support via async/await (v2.0+) |
| "You need a JavaScript framework" | Flask can serve Vue/React via blueprints |

---

**What to read next:** [01-anatomy.md](01-anatomy.md) — What is a Flask app made of?
""",

        "01-anatomy.md": """# Anatomy of a Flask Application

A Flask application is built from these core units:

```
┌─────────────────────────────────────┐
│      Flask() instance               │  [app.py]
│  ┌──────────────────────────────┐   │
│  │ Routes (URL → function)      │  ├─ @app.route('/')
│  │ Config (settings, secrets)   │  ├─ app.config['DEBUG'] = True
│  │ Templates (Jinja)            │  ├─ app.jinja_env
│  │ Hooks (before/after request) │  ├─ @app.before_request
│  │ Error handlers (404, 500)    │  ├─ @app.errorhandler(404)
│  │ Extensions (SQLAlchemy, etc) │  ├─ db = SQLAlchemy(app)
│  └──────────────────────────────┘   │
└─────────────────────────────────────┘
```

---

## The Minimal App

```python
# app.py
from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return 'Hello, World!'

if __name__ == '__main__':
    app.run()
```

**Run:** `python app.py` or `flask run`  
**Visit:** http://127.0.0.1:5000

---

## Core Building Blocks

### 1. The Flask Object

```python
app = Flask(__name__)  # Create a WSGI application
```

The Flask instance is a container for:
- Routes
- Config
- Registered extensions
- Middleware
- Error handlers

### 2. Routes (Views)

```python
@app.route('/users/<int:user_id>')
def get_user(user_id):
    return {'id': user_id, 'name': 'Alice'}
```

Maps HTTP request → Python function.  
Supports GET, POST, PUT, DELETE, PATCH.

### 3. Config

```python
# Option A: Dictionary
app.config['DEBUG'] = True
app.config['DATABASE_URL'] = 'postgresql://...'

# Option B: File + Environment
app.config.from_object('config.DevelopmentConfig')
app.config.from_envvar('CONFIG_FILE')  # Read from env var
```

### 4. Template Rendering

```python
# app.py
@app.route('/posts')
def posts():
    return render_template('posts.html', posts=get_posts())

# templates/posts.html
{% for post in posts %}
    <h2>{{ post.title }}</h2>
    <p>{{ post.content }}</p>
{% endfor %}
```

### 5. Hooks (Lifecycle)

```python
@app.before_request        # Before every request
def log_request():
    print(f"{request.method} {request.path}")

@app.after_request         # After every request
def add_headers(response):
    response.headers['X-Custom'] = 'value'
    return response

@app.teardown_request      # Clean up (even on error)
def close_db(error):
    db.close()
```

### 6. Error Handlers

```python
@app.errorhandler(404)
def not_found(error):
    return {'error': 'Page not found'}, 404

@app.errorhandler(Exception)
def handle_error(error):
    return {'error': str(error)}, 500
```

---

## Common Anti-Patterns

| ❌ Don't Do | ✅ Do This Instead |
|---|---|
| Global database in module | Use app.app_context() + extension |
| Logic in routes | Extract to separate functions |
| Hardcode config | Use app.config + environment variables |
| Circular imports | Use blueprints for modular structure |
| Sync-only blocking I/O | Use async views or background tasks (Celery) |

---

## Request/Response Flow Diagram

```
1. Browser sends HTTP request
                ↓
2. Flask routing matches URL → finds function
                ↓
3. @before_request hooks execute
                ↓
4. Route function (view) runs
                ↓
5. @after_request hooks execute
                ↓
6. Response sent to browser
                ↓
7. @teardown_request hooks execute (cleanup)
```

---

**What to read next:** [02-core-architecture.md](02-core-architecture.md) — How routing and contexts work
""",

        "02-core-architecture.md": """# Core Architecture: Routing, Contexts, and Request Handling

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
""",

        "03-system-mechanics.md": """# System Mechanics: Request Lifecycle and Error Handling

---

## Complete Request Lifecycle

```
Client sends HTTP request
  │
  ├─→ Web server (e.g., Gunicorn) receives it
  │
  ├─→ Flask.__call__() is invoked (WSGI interface)
  │
  ├─→ AppContext is created
  │     → current_app becomes available
  │
  ├─→ RequestContext is created
  │     → request, session, g available
  │
  ├─→ request_started signal fires
  │
  ├─→ @before_request hooks execute (in registration order)
  │     (if any hook returns a value, skip to response)
  │
  ├─→ URL routing matches (werkzeug routing)
  │     → if no match → 404 Not Found
  │
  ├─→ Route function (view) executes
  │     → if unhandled exception → error handler invoked
  │
  ├─→ @after_request hooks execute (in REVERSE registration order)
  │     (runs even if view raised exception)
  │
  ├─→ request_finished signal fires
  │
  ├─→ RequestContext is popped
  │     → request, session, g no longer available
  │
  ├─→ @teardown_request hooks execute
  │     → runs even if errors occurred (cleanup)
  │     → return value ignored
  │
  ├─→ AppContext is popped
  │     → current_app no longer available
  │
  └─→ Response sent to client
```

---

## Error Handling

### Built-in Error Handlers

```python
@app.errorhandler(404)
def not_found(e):
    return {'error': 'Not found'}, 404

@app.errorhandler(500)
def server_error(e):
    return {'error': 'Server error'}, 500

@app.errorhandler(Exception)
def handle_any(e):
    return {'error': str(e)}, 500
```

### Raising HTTP Errors

```python
from flask import abort

@app.route('/users/<int:user_id>')
def get_user(user_id):
    user = User.query.get(user_id)
    if not user:
        abort(404)  # Raises HTTPException
    return user.to_dict()
```

### Custom Exceptions

```python
class ValidationError(Exception):
    pass

@app.errorhandler(ValidationError)
def handle_validation(e):
    return {'error': str(e)}, 400

@app.route('/posts', methods=['POST'])
def create_post():
    if not request.form.get('title'):
        raise ValidationError('Title is required')
    # ...
```

---

## Sessions and Cookies

```python
@app.route('/login', methods=['POST'])
def login():
    user = authenticate(request.form['password'])
    session['user_id'] = user.id  # Encrypted cookie
    return redirect('/')

@app.route('/profile')
def profile():
    user_id = session.get('user_id')
    if not user_id:
        abort(401)
    return f"Welcome {user_id}"

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')
```

**Important:** Sessions are cryptographically signed but NOT encrypted. Client can read them. Use `SESSION_COOKIE_SECURE = True` in production.

---

## Request Object Commonly Used

| Attribute | Example |
|-----------|---------|
| `request.method` | 'GET', 'POST', 'PUT' |
| `request.path` | '/users/42' |
| `request.args` | {'page': '1'} (query string) |
| `request.form` | {'username': 'alice'} (POST data) |
| `request.files` | {'file': FileStorage(...)} |
| `request.json` | {'key': 'value'} (parsed JSON) |
| `request.headers` | {'User-Agent': 'Mozilla...'} |
| `request.cookies` | {'session_id': 'abc123'} |
| `request.remote_addr` | '192.168.1.1' |

---

## Response Object

```python
from flask import make_response

@app.route('/data')
def data():
    # Option 1: Return dict (JSON)
    return {'key': 'value'}  # → 200 OK, Content-Type: application/json
    
    # Option 2: Return string (HTML)
    return '<h1>Hello</h1>'  # → 200 OK, Content-Type: text/html
    
    # Option 3: Return tuple (response + status + headers)
    return {'data': None}, 404, {'X-Custom': 'value'}
    
    # Option 4: Return Response object
    resp = make_response('Hello')
    resp.headers['X-Rate-Limit'] = '100'
    return resp

@app.route('/file')
def file():
    return send_file('uploads/image.jpg')  # Streaming

@app.route('/redirect')
def redirect_route():
    return redirect('/new-path')  # HTTP 302
```

---

## Decorators and View Functions

### Function vs. Class-Based Views

```python
# Function-based (common)
@app.route('/posts', methods=['GET', 'POST'])
def posts():
    if request.method == 'POST':
        # Handle create
    else:
        # Handle list
    return ...

# Class-based (for DRY)
from flask.views import MethodView

class PostAPI(MethodView):
    def get(self):
        return {'posts': [...]}
    
    def post(self):
        return {'id': 1}, 201

app.add_url_rule('/posts', view_func=PostAPI.as_view('posts'))
```

---

## Testing

Flask provides a test client:

```python
def test_hello():
    app = create_app('testing')
    client = app.test_client()
    
    response = client.get('/')
    assert response.status_code == 200
    assert response.json == {'hello': 'world'}

def test_post():
    client = app.test_client()
    response = client.post('/users', json={'name': 'Alice'})
    assert response.status_code == 201
```

**Key:** Test client doesn't require a running server. It calls Flask directly.

---

**What to read next:** [04-hands-on-guide.md](04-hands-on-guide.md) — Build your first Flask app
""",

        "04-hands-on-guide.md": """# Hands-On Guide: Build Your First Flask App in 4 Minutes

Choose your path:

---

## Path 1: Hello World (Simplest)

**Goal:** One route, no external dependencies  
**Time:** 2 minutes

```bash
mkdir hello-flask && cd hello-flask
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
pip install flask
```

```python
# app.py
from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return {'message': 'Hello, World!'}

if __name__ == '__main__':
    app.run(debug=True)
```

```bash
python app.py
# Visit http://127.0.0.1:5000/
```

---

## Path 2: URL Parameters & Templates (Useful)

**Goal:** Dynamic routes + HTML rendering  
**Time:** 4 minutes

```bash
# Same setup as Path 1, but create templates/
mkdir templates
```

```python
# app.py
from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/user/<name>')
def user(name):
    return render_template('user.html', name=name)

if __name__ == '__main__':
    app.run(debug=True)
```

```html
<!-- templates/home.html -->
<!DOCTYPE html>
<h1>Welcome</h1>
<a href="/user/alice">View Alice's profile</a>
```

```html
<!-- templates/user.html -->
<!DOCTYPE html>
<h1>Profile: {{ name }}</h1>
<p>Welcome, {{ name | upper }}!</p>
```

**Test:**
- http://127.0.0.1:5000/ → Shows "Welcome"
- http://127.0.0.1:5000/user/alice → Shows "ALICE"

---

## Path 3: Form Handling & Database (Real Apps)

**Goal:** User input + SQLite storage  
**Time:** 8 minutes

```bash
pip install flask-sqlalchemy
```

```python
# app.py
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SECRET_KEY'] = 'dev'

db = SQLAlchemy(app)

# Model
class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)

# Create tables
with app.app_context():
    db.create_all()

@app.route('/')
def list_posts():
    posts = Post.query.all()
    return render_template('list.html', posts=posts)

@app.route('/create', methods=['GET', 'POST'])
def create_post():
    if request.method == 'POST':
        post = Post(
            title=request.form['title'],
            content=request.form['content']
        )
        db.session.add(post)
        db.session.commit()
        return redirect(url_for('list_posts'))
    return render_template('create.html')

@app.route('/post/<int:id>')
def view_post(id):
    post = Post.query.get_or_404(id)
    return render_template('view.html', post=post)

if __name__ == '__main__':
    app.run(debug=True)
```

```html
<!-- templates/list.html -->
<!DOCTYPE html>
<h1>Posts</h1>
<a href="/create">New Post</a>
{% for post in posts %}
    <div>
        <h2><a href="/post/{{ post.id }}">{{ post.title }}</a></h2>
        <p>{{ post.content[:50] }}...</p>
    </div>
{% endfor %}
```

```html
<!-- templates/create.html -->
<!DOCTYPE html>
<h1>New Post</h1>
<form method="post">
    <input type="text" name="title" required>
    <textarea name="content" required></textarea>
    <button type="submit">Create</button>
</form>
```

```html
<!-- templates/view.html -->
<!DOCTYPE html>
<h1>{{ post.title }}</h1>
<p>{{ post.content }}</p>
<a href="/">Back</a>
```

**Test:**
1. http://127.0.0.1:5000/ → Empty list
2. Click "New Post", fill form, submit
3. Post appears in list
4. Click post to view

---

## Path 4: REST API with JSON (Modern)

**Goal:** JSON endpoints for a mobile/SPA client  
**Time:** 6 minutes

```python
# app.py
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///api.db'
db = SQLAlchemy(app)

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    price = db.Column(db.Float)

with app.app_context():
    db.create_all()

# GET /items → list all
@app.route('/api/items', methods=['GET'])
def list_items():
    items = Item.query.all()
    return jsonify([{'id': i.id, 'name': i.name, 'price': i.price} for i in items])

# POST /items → create
@app.route('/api/items', methods=['POST'])
def create_item():
    data = request.get_json()
    item = Item(name=data['name'], price=data['price'])
    db.session.add(item)
    db.session.commit()
    return jsonify({'id': item.id}), 201

# GET /items/<id> → read one
@app.route('/api/items/<int:id>')
def get_item(id):
    item = Item.query.get_or_404(id)
    return jsonify({'id': item.id, 'name': item.name, 'price': item.price})

# PUT /items/<id> → update
@app.route('/api/items/<int:id>', methods=['PUT'])
def update_item(id):
    item = Item.query.get_or_404(id)
    data = request.get_json()
    item.name = data.get('name', item.name)
    item.price = data.get('price', item.price)
    db.session.commit()
    return jsonify({'id': item.id})

# DELETE /items/<id> → delete
@app.route('/api/items/<int:id>', methods=['DELETE'])
def delete_item(id):
    item = Item.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    return '', 204

if __name__ == '__main__':
    app.run(debug=True)
```

**Test with curl:**
```bash
# Create
curl -X POST http://127.0.0.1:5000/api/items \\
  -H "Content-Type: application/json" \\
  -d '{"name": "Laptop", "price": 999}'

# List
curl http://127.0.0.1:5000/api/items

# Update
curl -X PUT http://127.0.0.1:5000/api/items/1 \\
  -H "Content-Type: application/json" \\
  -d '{"price": 899}'

# Delete
curl -X DELETE http://127.0.0.1:5000/api/items/1
```

---

**What to read next:** [05-patterns-catalog.md](05-patterns-catalog.md) — Reusable architectural patterns
""",

        "05-patterns-catalog.md": """# Patterns Catalog: Reusable Solutions in Flask

---

## Pattern Decision Tree

```
I want to...
│
├─ Organize my app into modules
│   └─ Use Blueprints [Pattern 1]
│
├─ Create multiple app instances
│   └─ Use Application Factory [Pattern 2]
│
├─ Check user permissions
│   └─ Use Decorators [Pattern 3]
│
├─ Run something before/after requests
│   └─ Use Hooks [Pattern 4]
│
├─ Reuse HTML layouts
│   └─ Use Template Inheritance [Pattern 5]
│
├─ Show temporary messages to users
│   └─ Use Flash Messages [Pattern 6]
│
├─ Access a database
│   └─ Use SQLAlchemy Integration [Pattern 7]
│
├─ Handle user file uploads
│   └─ Use File Upload Pattern [Pattern 8]
│
├─ Run long tasks without blocking
│   └─ Use Celery Background Jobs [Pattern 9]
│
└─ Cache expensive operations
    └─ Use Caching [Pattern 10]
```

---

## Pattern 1: Blueprints (Modular Apps)

**Use when:** App has multiple logical "sections" (auth, admin, API)

```python
# auth/routes.py
from flask import Blueprint

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    return {'status': 'login page'}

@auth_bp.route('/logout')
def logout():
    return {'status': 'logged out'}
```

```python
# app.py
from flask import Flask
from auth.routes import auth_bp

app = Flask(__name__)
app.register_blueprint(auth_bp, url_prefix='/auth')

# Routes become:
# /auth/login
# /auth/logout
```

---

## Pattern 2: Application Factory

**Use when:** You need multiple app instances (testing, multiple configs)

```python
def create_app(config_name='development'):
    app = Flask(__name__)
    app.config.from_object(f'config.{config_name.title()}Config')
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app)
    
    # Register blueprints
    from . import auth, api
    app.register_blueprint(auth.bp)
    app.register_blueprint(api.bp, url_prefix='/api')
    
    return app

# Usage
dev_app = create_app('development')
test_app = create_app('testing')
```

---

## Pattern 3: Custom Decorators for Access Control

**Use when:** You need to protect routes

```python
from functools import wraps
from flask import g, abort

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if g.user is None:
            abort(401)
        return f(*args, **kwargs)
    return decorated

def admin_only(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not (g.user and g.user.is_admin):
            abort(403)
        return f(*args, **kwargs)
    return decorated

@app.route('/profile')
@login_required
def profile():
    return f"Hello {g.user.name}"

@app.route('/admin')
@admin_only
def admin():
    return "Admin panel"
```

---

## Pattern 4: Before/After Request Hooks

**Use when:** You need common logic before/after every request

```python
@app.before_request
def load_user():
    g.user = User.query.get(session.get('user_id'))
    g.db = get_db()

@app.after_request
def add_headers(response):
    response.headers['X-Frame-Options'] = 'DENY'
    return response

@app.teardown_request
def cleanup(error):
    db.session.close()
```

---

## Pattern 5: Template Inheritance

**Use when:** You have a common layout (nav, footer)

```html
<!-- base.html -->
<!DOCTYPE html>
<html>
<head>
    <title>{% block title %}My App{% endblock %}</title>
</head>
<body>
    <nav>{% include 'nav.html' %}</nav>
    <main>
        {% block content %}{% endblock %}
    </main>
    <footer>© 2024</footer>
</body>
</html>

<!-- posts.html -->
{% extends "base.html" %}

{% block title %}Posts{% endblock %}

{% block content %}
    <h1>All Posts</h1>
    {% for post in posts %}
        <article>{{ post.title }}</article>
    {% endfor %}
{% endblock %}
```

---

## Pattern 6: Flash Messages

**Use when:** You want to show temporary success/error messages

```python
from flask import flash

@app.route('/create', methods=['POST'])
def create():
    # ... validation ...
    post = Post.create(...)
    db.session.commit()
    flash('Post created!', 'success')
    return redirect(url_for('list_posts'))

@app.route('/delete/<int:id>')
def delete(id):
    post = Post.query.get_or_404(id)
    db.session.delete(post)
    db.session.commit()
    flash('Post deleted!', 'success')
    return redirect(url_for('list_posts'))
```

```html
<!-- Display in template -->
{% for msg in get_flashed_messages() %}
    <div class="flash">{{ msg }}</div>
{% endfor %}

<!-- Or with categories -->
{% for msg in get_flashed_messages(category_filter=['success', 'error']) %}
    <div class="flash-{{ category }}">{{ msg }}</div>
{% endfor %}
```

---

## Pattern 7: Database: SQLAlchemy

**Use when:** You need persistence beyond memory

```python
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    
    def to_dict(self):
        return {'id': self.id, 'username': self.username}

with app.app_context():
    db.create_all()

# CRUD
user = User(username='alice', email='alice@example.com')
db.session.add(user)
db.session.commit()

users = User.query.all()
user = User.query.get(1)
user = User.query.filter_by(username='alice').first()

user.username = 'alice123'
db.session.commit()

db.session.delete(user)
db.session.commit()
```

---

## Pattern 8: File Uploads

**Use when:** Users upload files

```python
from werkzeug.utils import secure_filename

UPLOAD_DIR = 'uploads/'
ALLOWED_EXTENSIONS = {'pdf', 'txt', 'jpg', 'png'}
MAX_FILE_SIZE = 1024 * 1024  # 1 MB

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        abort(400, 'No file part')
    
    file = request.files['file']
    if file.filename == '':
        abort(400, 'No selected file')
    
    if not allowed_file(file.filename):
        abort(400, 'File type not allowed')
    
    if len(file.read()) > MAX_FILE_SIZE:
        abort(413, 'File too large')
    
    file.seek(0)
    filename = secure_filename(file.filename)
    file.save(os.path.join(UPLOAD_DIR, filename))
    return {'filename': filename}
```

---

## Pattern 9: Background Tasks (Celery)

**Use when:** Long operations should not block requests

```bash
pip install celery redis
```

```python
from celery import Celery

celery = Celery(__name__, broker='redis://localhost')

@celery.task
def send_email(to, subject, body):
    # Long-running operation
    smtp = SMTP('mailserver')
    smtp.send_message(...)
    time.sleep(5)  # Simulate

@app.route('/signup', methods=['POST'])
def signup():
    user = User.create(email=request.form['email'])
    
    # Queue the task (doesn't block)
    send_email.delay(user.email, 'Welcome!', 'Thanks for signing up')
    
    return {'status': 'Check your email'}
```

**Run:** `celery -A app.celery worker`

---

## Pattern 10: Caching

**Use when:** Operations are expensive (DB queries, API calls)

```bash
pip install flask-caching redis
```

```python
from flask_caching import Cache

cache = Cache(config={'CACHE_TYPE': 'redis'})
cache.init_app(app)

@app.route('/stats')
@cache.cached(timeout=300)  # Cache for 5 minutes
def stats():
    return {
        'users': User.query.count(),
        'posts': Post.query.count(),
        'comments': Comment.query.count(),
    }

# Invalidate manually
@app.route('/admin/clear-cache')
def clear():
    cache.clear()
    return 'Cache cleared!'
```

---

**What to read next:** [05b-real-world-examples.md](05b-real-world-examples.md) — Complete working projects
"""
    }

    # Add remaining files (will create stub files for now and you can expand)
    files.update({
        "05b-real-world-examples.md": """# Real-World Examples: Complete Working Projects

---

## Example 1: Simple Blog with Comments

```
blog/
├── app.py              # Main application
├── models.py           # Database models
├── templates/
│   ├── base.html       # Layout
│   ├── index.html      # Post list
│   ├── post.html       # Single post + comments
│   └── create.html     # New post form
└── requirements.txt
```

```python
# models.py
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100), default='Anonymous')
    created_at = db.Column(db.DateTime, default=datetime.now)
    comments = db.relationship('Comment', backref='post', lazy=True, cascade='all, delete')

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100), default='Anonymous')
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'))
    created_at = db.Column(db.DateTime, default=datetime.now)

# app.py
from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, Post, Comment

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SECRET_KEY'] = 'dev-key'

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template('index.html', posts=posts)

@app.route('/post/<int:id>')
def view_post(id):
    post = Post.query.get_or_404(id)
    return render_template('post.html', post=post)

@app.route('/post/<int:id>/comment', methods=['POST'])
def add_comment(id):
    post = Post.query.get_or_404(id)
    comment = Comment(
        text=request.form['text'],
        author=request.form.get('author', 'Anonymous'),
        post_id=post.id
    )
    db.session.add(comment)
    db.session.commit()
    flash('Comment added!')
    return redirect(url_for('view_post', id=post.id))

@app.route('/create', methods=['GET', 'POST'])
def create():
    if request.method == 'POST':
        post = Post(
            title=request.form['title'],
            content=request.form['content'],
            author=request.form.get('author', 'Anonymous')
        )
        db.session.add(post)
        db.session.commit()
        flash('Post created!')
        return redirect(url_for('view_post', id=post.id))
    return render_template('create.html')

if __name__ == '__main__':
    app.run(debug=True)
```

---

## Example 2: JSON REST API with Authentication

A complete TODO API with user accounts.

```python
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_httpauth import HTTPBasicAuth
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todos.db'
app.config['SECRET_KEY'] = 'secret'

db = SQLAlchemy(app)
auth = HTTPBasicAuth()

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True)
    password = db.Column(db.String(255))
    todos = db.relationship('Todo', backref='user', lazy=True)
    
    def set_password(self, pwd):
        self.password = generate_password_hash(pwd)
    
    def check_password(self, pwd):
        return check_password_hash(self.password, pwd)

class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    done = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    created = db.Column(db.DateTime, default=datetime.now)

with app.app_context():
    db.create_all()

# Authentication
@auth.verify_password
def verify_password(username, password):
    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        return user

# Routes
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    user = User(username=data['username'])
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    return {'id': user.id}, 201

@app.route('/api/todos', methods=['GET'])
@auth.login_required
def get_todos():
    user = auth.current_user()
    todos = Todo.query.filter_by(user_id=user.id).all()
    return jsonify([{'id': t.id, 'title': t.title, 'done': t.done} for t in todos])

@app.route('/api/todos', methods=['POST'])
@auth.login_required
def create_todo():
    user = auth.current_user()
    data = request.get_json()
    todo = Todo(title=data['title'], user_id=user.id)
    db.session.add(todo)
    db.session.commit()
    return {'id': todo.id}, 201

@app.route('/api/todos/<int:id>', methods=['PUT'])
@auth.login_required
def update_todo(id):
    user = auth.current_user()
    todo = Todo.query.filter_by(id=id, user_id=user.id).first_or_404()
    data = request.get_json()
    todo.done = data.get('done', todo.done)
    db.session.commit()
    return {'id': todo.id, 'done': todo.done}

@app.route('/api/todos/<int:id>', methods=['DELETE'])
@auth.login_required
def delete_todo(id):
    user = auth.current_user()
    todo = Todo.query.filter_by(id=id, user_id=user.id).first_or_404()
    db.session.delete(todo)
    db.session.commit()
    return '', 204

if __name__ == '__main__':
    app.run(debug=True)
```

---

## Example 3: Admin Dashboard with Roles

```python
from functools import wraps
from flask import Flask, render_template, session, redirect, url_for, g, abort

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret'

# Mock users database
USERS = {
    'admin': {'password': 'admin123', 'role': 'admin'},
    'user': {'password': 'user123', 'role': 'user'},
}

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        g.user = session['user']
        g.role = USERS[session['user']]['role']
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user' not in session or USERS[session['user']]['role'] != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in USERS and USERS[username]['password'] == password:
            session['user'] = username
            return redirect(url_for('dashboard'))
        return 'Invalid credentials'
    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=g.user, role=g.role)

@app.route('/admin')
@admin_required
def admin():
    return render_template('admin.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
```

---

## Common Real-World Extensions

| Use Case | Extension | Code |
|----------|-----------|------|
| ORM | Flask-SQLAlchemy | `db = SQLAlchemy(app)` |
| Database migrations | Flask-Migrate | `Migrate(app, db)` |
| Form validation | Flask-WTF | `@wtf.csrf.protect` |
| API docs | Flasgger | `Swagger(app)` |
| Admin panel | Flask-Admin | `Admin(app, db)` |
| Background tasks | Celery | `celery = Celery(app)` |
| Caching | Flask-Caching | `Cache(app)` |
| Login | Flask-Login | `LoginManager(app)` |

---

**What to read next:** [06-key-mechanisms.md](06-key-mechanisms.md) — Deep dive into Flask's context system
""",

        "06-key-mechanisms.md": """# Key Mechanisms: Context Stack and Request/App Lifecycle

---

## The Context Stack (The Magic)

Flask uses **context-local storage** via `contextvars` (Python 3.7+) to make `request`, `session`, `g` available without passing them everywhere.

### How It Works

```python
from flask import request

# At module-load time, request is a lazy proxy
# No context exists yet—that's OK

@app.route('/hello')
def hello():
    # Inside a request, the proxy resolves to the actual request object
    name = request.args.get('name')  # ✓ Works
    return f'Hello {name}'
```

### Under the Hood

```python
# Simplified version of Flask's globals.py
from contextvars import ContextVar

_request_ctx_stack = ContextVar('request')

class Request:
    pass

# The lazy proxy
class RequestProxy:
    def __getattr__(self, name):
        ctx = _request_ctx_stack.get()
        if ctx is None:
            raise RuntimeError('Working outside request context')
        return getattr(ctx.request, name)

request = RequestProxy()  # This is what you import
```

### Context Lifecycle

```
1. Request arrives at Flask
   
2. RequestContext created
   _request_ctx_stack.set(ctx)  # Push to context var
   
3. @before_request hooks run (context available)
   
4. View function runs (context available)
   
5. Response is constructed
   
6. @after_request hooks run (context available)
   
7. RequestContext popped
   _request_ctx_stack.set(None)  # Remove from context var
   
8. @teardown_request hooks run (context is GONE)
```

---

## Request Object Deep Dive

The `Request` object wraps Werkzeug's request environment:

```python
@app.route('/request-info', methods=['GET', 'POST'])
def request_info():
    return {
        'method': request.method,           # GET, POST, etc.
        'path': request.path,               # /request-info
        'host': request.host,               # localhost:5000
        'remote_addr': request.remote_addr, # 127.0.0.1
        'args': dict(request.args),         # ?key=value
        'form': dict(request.form),         # POST body (form)
        'json': request.get_json(),         # POST body (JSON)
        'files': list(request.files),       # Uploaded files
        'cookies': request.cookies,         # Cookies sent
        'headers': dict(request.headers),   # HTTP headers
        'environ': request.environ,         # Raw WSGI environ
    }
```

---

## Application Context vs Request Context

```python
# AppContext provides: current_app
with app.app_context():
    current_app.config['DEBUG']  # ✓ Works
    current_app.jinja_env        # ✓ Works
    request.path                 # ✗ Error: no request context

# RequestContext provides: request, session, g
with app.test_request_context('/hello'):
    request.path                 # ✓ Works
    session['user_id'] = 1       # ✓ Works
    g.user = 'alice'             # ✓ Works
    current_app.config           # ✗ Error: no app context (actually, request context creates app context)
```

---

## The Request/Response Cycle (In Detail)

```python
# 1. RequestContext is created
ctx = self.request_context(environ)
ctx.push()

# This sets up:
# - g (empty namespace)
# - request (from WSGI environ)
# - session (from request cookies)

# 2. @before_request hooks
for func in self.before_request_funcs[None]:
    rv = func()
    if rv is not None:
        return self.make_response(rv)  # Skip to response

# 3. Route matching & view execution
adapter = ctx.match(request.path)
endpoint, values = adapter.match()
view_func = self.view_functions[endpoint]
return view_func(**values)

# 4. @after_request hooks (even if view raised exception)
for func in self.after_request_funcs[None]:
    response = func(response)

# 5. @teardown_request hooks (cleanup, context is active)
for func in self.teardown_request_funcs[None]:
    func(exc)

# 6. RequestContext is popped
ctx.pop()

# request/session/g are no longer available
```

---

## Error Propagation

```python
# If view raises an exception:

@app.route('/error')
def error():
    raise ValueError('Oops!')  # Exception raised

# 1. No @after_request hooks run
# 2. Error handlers are called
# 3. @teardown_request still runs (cleanup)
# 4. Response (error page) is sent

@app.errorhandler(ValueError)
def handle_value_error(e):
    return {'error': str(e)}, 400
```

---

## Testing with Contexts

```python
def test_request_context():
    with app.test_request_context('/hello?name=Alice'):
        # request, session, g available
        assert request.path == '/hello'
        assert request.args.get('name') == 'Alice'

def test_app_context():
    with app.app_context():
        # current_app available
        assert current_app.config['DEBUG']

def test_client():
    client = app.test_client()
    # No context management needed—client.get() handles it
    response = client.get('/hello?name=Alice')
    assert response.status_code == 200
```

---

## Session Management

Sessions are **encrypted cookies**:

```python
@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    session['user_id'] = 123
    # Serialized and encrypted → sent as cookie
    return redirect('/')

@app.route('/profile')
def profile():
    user_id = session.get('user_id')
    # Cookie is decrypted and deserialized
    if user_id:
        return f'User {user_id}'
    abort(401)
```

**Important:** Cookies are signed but NOT encrypted. Client can read but not modify.

---

**What to read next:** [07-bundled-resources.md](07-bundled-resources.md) — Directory map and file roles
""",

        "07-bundled-resources.md": r"""# Bundled Resources: Files, Directories, and Roles

---

## Repository Structure

```
flask/
├── README.md                   # Getting started
├── LICENSE.txt                 # BSD 3-Clause
├── pyproject.toml              # Package config, dependencies
│
├── src/flask/                  # Main library code
│   ├── __init__.py             # Public API exports
│   ├── app.py                  # Flask class (1500 lines)
│   ├── ctx.py                  # Request/App context classes
│   ├── blueprints.py           # Blueprint class
│   ├── routing.py              # URL routing wrappers
│   ├── views.py                # View helpers (MethodView)
│   ├── helpers.py              # Response helpers (redirect, abort, etc.)
│   ├── globals.py              # Lazy proxies (request, session, g, current_app)
│   ├── sessions.py             # Session cookie handling
│   ├── config.py               # Config class
│   ├── templating.py           # Jinja2 integration
│   ├── testing.py              # Test client
│   ├── cli.py                  # Command-line interface
│   ├── signals.py              # Event system
│   ├── wrappers.py             # Request/Response classes
│   ├── json                    # JSON encode/decode
│   ├── sansio                  # Pure-Python request/response
│   └── ...
│
├── tests/                      # Test suite (~4500 tests)
│   ├── test_basic.py           # Basic functionality
│   ├── test_routing.py         # URL routing
│   ├── test_templating.py      # Jinja integration
│   ├── test_ctx.py             # Context behavior
│   └── ...
│
├── docs/                       # Sphinx documentation
│   ├── conf.py                 # Sphinx config
│   ├── index.rst               # Documentation root
│   ├── tutorial/               # Step-by-step guides
│   ├── patterns/               # Common patterns
│   └── ...
│
├── examples/                   # Example projects
│   ├── tutorial                # Blog example
│   ├── deform                  # Form handling
│   ├── async_await             # Async views
│   └── ...
│
└── .github/
    └── workflows/              # CI/CD (GitHub Actions)
```

---

## Key Files and Their Roles

### The Core (Read These First)

| File | Lines | Purpose | Read If |
|------|-------|---------|---------|
| `__init__.py` | 100 | Public API | Understanding exports |
| `app.py` | 1500 | Flask class | Understanding lifecycle |
| `ctx.py` | 400 | Contexts | Understanding state management |
| `globals.py` | 200 | Lazy proxies | Understanding request/session/g |

### Routing & Request Handling

| File | Lines | Purpose |
|------|-------|---------|
| `routing.py` | 200 | URL routing wrapper (Werkzeug) |
| `views.py` | 150 | MethodView class |
| `wrappers.py` | 300 | Request/Response classes |
| `helpers.py` | 600 | abort, redirect, send_file, etc. |

### Features

| File | Lines | Purpose |
|------|-------|---------|
| `blueprints.py` | 300 | Modular app organization |
| `sessions.py` | 400 | Session cookie handling |
| `templating.py` | 200 | Jinja2 integration |
| `config.py` | 100 | Config class |
| `testing.py` | 400 | Test client |
| `cli.py` | 300 | \`flask\` command |
| `signals.py` | 200 | Event system |

---

## Code Organization Pattern

```
src/flask/
├── Direct app logic
│   ├── app.py          → Flask class
│   ├── blueprints.py   → Blueprint class
│   ├── ctx.py          → Context classes
│   └── routing.py      → Routing wrapper
│
├── Request handling
│   ├── wrappers.py     → Request/Response
│   ├── helpers.py      → Response helpers
│   └── sessions.py     → Session cookies
│
├── Data/State
│   ├── globals.py      → Lazy proxies
│   ├── config.py       → Configuration
│   ├── templating.py   → Templates
│   └── json/           → JSON handling
│
└── Infrastructure
    ├── testing.py      → Test client
    ├── cli.py          → CLI
    ├── signals.py      → Events
    └── sansio/         → Pure Python (no I/O)
```

---

## Entry Points

**Where to start reading:**

1. **Understanding what Flask is**
   - `README.md` (project overview)
   - `src/flask/__init__.py` (public API)

2. **Understanding the app lifecycle**
   - `src/flask/app.py` (Flask class)
   - `src/flask/ctx.py` (context system)

3. **Understanding routing**
   - `src/flask/routing.py` (URL routing)
   - `tests/test_routing.py` (examples)

4. **Understanding requests**
   - `src/flask/wrappers.py` (Request class)
   - `src/flask/helpers.py` (helpers like abort, redirect)

---

## File Size Reference

```
app.py          ~1500 lines   (Core Flask class)
helpers.py      ~600 lines    (Response helpers)
views.py        ~150 lines    (MethodView)
routing.py      ~200 lines    (Routing wrapper)
ctx.py          ~400 lines    (Contexts)
blueprints.py   ~300 lines    (Blueprints)
wrappers.py     ~300 lines    (Request/Response)
sessions.py     ~400 lines    (Sessions)
globals.py      ~200 lines    (Lazy proxies)
testing.py      ~400 lines    (Test client)
cli.py          ~300 lines    (CLI)
```

**Total:** ~4600 lines of core Flask code

---

## Dependencies

```
werkzeug        → WSGI routing, request/response
jinja2          → Template engine
click           → CLI framework
itsdangerous    → Data signing (sessions)
```

---

**What to read next:** [08-advanced-workflow.md](08-advanced-workflow.md) — Testing, debugging, and iteration
""",

        "08-advanced-workflow.md": """# Advanced Workflow: Testing, Debugging, and Iteration

---

## Testing Strategies

### Unit Testing (Test Functions)

```python
# app.py
def add(a, b):
    return a + b

# test_app.py
import unittest
from app import add

class TestMath(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)

if __name__ == '__main__':
    unittest.main()
```

### Integration Testing (Test Routes)

```python
def test_home_route():
    app = create_app('testing')
    client = app.test_client()
    
    response = client.get('/')
    assert response.status_code == 200
    assert 'Hello' in response.data.decode()

def test_login_required():
    app = create_app('testing')
    client = app.test_client()
    
    response = client.get('/profile')
    assert response.status_code == 401

def test_login_and_access():
    app = create_app('testing')
    client = app.test_client()
    
    # Login
    response = client.post('/login', data={
        'username': 'alice',
        'password': 'secret'
    })
    assert response.status_code == 302
    
    # Access protected route
    response = client.get('/profile')
    assert response.status_code == 200
```

### Testing with Fixtures (Pytest)

```bash
pip install pytest pytest-flask
```

```python
# conftest.py
import pytest
from app import create_app, db

@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

# test_app.py
def test_home(client):
    response = client.get('/')
    assert response.status_code == 200
```

---

## Debugging Techniques

### Using the Debugger

```python
# app.py
import pdb

@app.route('/debug-route')
def debug():
    pdb.set_trace()  # Breaks here in development
    return 'OK'
```

### Using Debug Mode

```bash
export FLASK_ENV=development
export FLASK_DEBUG=1
flask run
```

**Enables:** Auto-reload, interactive debugger, better error pages

### Logging

```python
import logging

app.logger.setLevel(logging.DEBUG)
app.logger.debug('Debug message')
app.logger.info('Info message')
app.logger.error('Error message')

@app.route('/log-test')
def log_test():
    app.logger.info(f'Request: {request.method} {request.path}')
    return 'OK'
```

---

## Performance Profiling

### Profiling Routes

```bash
pip install flask-profiler
```

```python
from flask_profiler import Profiler

profiler = Profiler()
profiler.init_app(app)

@app.route('/slow')
def slow():
    return sum([i**2 for i in range(1_000_000)])

# Visit http://127.0.0.1:5000/flask-profiler/
```

### Finding Bottlenecks

```python
import cProfile
import pstats

@app.route('/profile')
def profile_route():
    profiler = cProfile.Profile()
    profiler.enable()
    
    result = slow_function()
    
    profiler.disable()
    stats = pstats.Stats(profiler)
    stats.sort_stats('cumulative').print_stats(10)
    
    return result
```

---

## Database Query Debugging

```bash
pip install sqlalchemy
```

```python
from sqlalchemy import event

# Log all SQL queries
@event.listens_for(db.engine, "before_cursor_execute")
def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    app.logger.debug(f"SQL: {statement} | Params: {parameters}")

# Or use app config
app.config['SQLALCHEMY_ECHO'] = True  # Print all SQL
```

---

## Development Workflow

```
1. Make code change
   
2. Flask auto-reloads (if DEBUG=1)
   
3. Browser refresh (or Ctrl+R)
   
4. See changes immediately
   
5. If error: interactive debugger appears
   - Inspect variables
   - Execute commands
   - Understand failure
```

---

## Environment-Based Configuration

```python
# config.py
class Config:
    DEBUG = False
    TESTING = False
    SQLALCHEMY_ECHO = False

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_ECHO = True

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

class ProductionConfig(Config):
    pass

# app.py
def create_app(env='development'):
    app = Flask(__name__)
    app.config.from_object(f'config.{env.title()}Config')
    return app
```

---

## Deployment Checklist

```
✓ DEBUG = False
✓ SECRET_KEY = (strong random value from environment)
✓ Database pointing to production server
✓ CORS/CSRF protection enabled
✓ SSL/HTTPS configured
✓ Error logging configured
✓ Performance monitoring
✓ Database backups
✓ All tests passing
```

---

**What to read next:** [09-domain-specifics.md](09-domain-specifics.md) — Templates, sessions, and JSON APIs
""",

        "09-domain-specifics.md": """# Domain-Specifics: Templates, Sessions, JSON APIs

---

## Jinja2 Template System

Flask uses **Jinja2** for HTML templating:

```html
<!-- templates/users.html -->
<!DOCTYPE html>
<body>
    <h1>Users</h1>
    
    <!-- Variables -->
    <p>Welcome {{ user.name }}!</p>
    
    <!-- Filters -->
    <p>{{ message | upper }}</p>
    <p>Joined: {{ user.created_at | strftime('%Y-%m-%d') }}</p>
    
    <!-- Conditionals -->
    {% if user.is_admin %}
        <p>Admin panel</p>
    {% endif %}
    
    <!-- Loops -->
    <ul>
    {% for item in items %}
        <li>{{ item.name }} (${{ item.price }})</li>
    {% endfor %}
    </ul>
    
    <!-- Template inheritance -->
    {% extends "base.html" %}
    
    <!-- Includes -->
    {% include "partials/sidebar.html" %}
    
    <!-- Macros (reusable templates) -->
    {% macro render_user(user) %}
        <div class="user">{{ user.name }}</div>
    {% endmacro %}
</body>
```

**Common Filters:**
- `{{ text | upper }}` → uppercase
- `{{ text | lower }}` → lowercase
- `{{ list | length }}` → list length
- `{{ date | strftime('%Y-%m-%d') }}` → format date
- `{{ json_obj | tojson }}` → convert to JSON

---

## Session Management Best Practices

```python
# Secure session configuration
app.config.update(
    SESSION_COOKIE_SECURE=True,      # HTTPS only
    SESSION_COOKIE_HTTPONLY=True,    # No JavaScript access
    SESSION_COOKIE_SAMESITE='Lax',   # CSRF protection
    PERMANENT_SESSION_LIFETIME=3600,  # 1 hour
)

@app.route('/login', methods=['POST'])
def login():
    user = verify_credentials(request.form)
    if user:
        session.permanent = True  # Respect PERMANENT_SESSION_LIFETIME
        session['user_id'] = user.id
        session['user_role'] = user.role
    return redirect('/')

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        abort(401)
    
    user_id = session['user_id']
    user_role = session.get('user_role', 'user')  # Default
    return render_template('profile.html', user_id=user_id, role=user_role)
```

---

## Building JSON APIs

### Basic CRUD API

```python
from flask import jsonify, request

@app.route('/api/posts', methods=['GET'])
def list_posts():
    posts = Post.query.all()
    return jsonify([p.to_dict() for p in posts])

@app.route('/api/posts', methods=['POST'])
def create_post():
    data = request.get_json()
    post = Post(
        title=data.get('title'),
        content=data.get('content'),
    )
    db.session.add(post)
    db.session.commit()
    return jsonify(post.to_dict()), 201

@app.route('/api/posts/<int:id>', methods=['GET'])
def get_post(id):
    post = Post.query.get_or_404(id)
    return jsonify(post.to_dict())

@app.route('/api/posts/<int:id>', methods=['PUT'])
def update_post(id):
    post = Post.query.get_or_404(id)
    data = request.get_json()
    post.title = data.get('title', post.title)
    post.content = data.get('content', post.content)
    db.session.commit()
    return jsonify(post.to_dict())

@app.route('/api/posts/<int:id>', methods=['DELETE'])
def delete_post(id):
    post = Post.query.get_or_404(id)
    db.session.delete(post)
    db.session.commit()
    return '', 204
```

### Pagination

```python
@app.route('/api/posts')
def list_posts():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    paginated = Post.query.paginate(page=page, per_page=per_page)
    
    return jsonify({
        'items': [p.to_dict() for p in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': page,
    })
```

### Error Responses

```python
@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad request'}), 400

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(error):
    app.logger.error(error)
    return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    
    # Validate
    if not data.get('username'):
        return jsonify({'error': 'Username required'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username taken'}), 409
    
    user = User(username=data['username'])
    db.session.add(user)
    db.session.commit()
    
    return jsonify(user.to_dict()), 201
```

---

## Content Negotiation

Serve HTML or JSON based on request:

```python
from flask import request

@app.route('/posts')
def posts():
    posts = Post.query.all()
    
    # Check Accept header
    if request.accept_mimetypes.get('application/json'):
        return jsonify([p.to_dict() for p in posts])
    
    return render_template('posts.html', posts=posts)
```

---

**What to read next:** [10-advanced-topics.md](10-advanced-topics.md) — Async, streaming, WSGI middleware
""",

        "10-advanced-topics.md": """# Advanced Topics: Async Views, Streaming, Middleware, and Deployment

---

## Async/Await Views (Flask 2.0+)

```python
import asyncio

@app.route('/async')
async def async_view():
    # Can use async operations
    result = await fetch_data()
    return {'data': result}

async def fetch_data():
    # Simulated async operation
    await asyncio.sleep(1)
    return 'Async data'
```

**Requirements:**
- Flask 2.0+
- Python 3.7+
- Run with: `gunicorn -w 1 -k uvicorn.workers.UvicornWorker app:app` (ASGI)

---

## Streaming Large Responses

```python
from flask import stream_with_context, request

@app.route('/large-file')
def download_large_file():
    def generate():
        for i in range(1000000):
            yield f"Line {i}\n"
    
    return stream_with_context(generate()), 200, {
        'Content-Type': 'text/plain',
        'Content-Disposition': 'attachment; filename="large.txt"',
    }

@app.route('/csv')
def csv_export():
    def generate_csv():
        yield "id,name,email\n"
        for user in User.query.all():
            yield f"{user.id},{user.name},{user.email}\n"
    
    return generate_csv(), 200, {
        'Content-Type': 'text/csv',
        'Content-Disposition': 'attachment; filename="users.csv"',
    }
```

---

## WSGI Middleware

Add middleware to your Flask app:

```python
from werkzeug.middleware.gzip import GZIPMiddleware

app = Flask(__name__)
app.wsgi_app = GZIPMiddleware(app.wsgi_app)

# Or add multiple
app.wsgi_app = MiddlewareA(MiddlewareB(MiddlewareC(app.wsgi_app)))
```

**Common Middleware:**
- `GZIPMiddleware` — Compress responses
- `ProxyFix` — Trust proxy headers (for Nginx/Apache)
- `MiniProfiler` — Request profiling

---

## Application Factory Pattern (Revisited)

```python
def create_app(config_name='development'):
    app = Flask(__name__)
    
    # Load config
    if config_name == 'testing':
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    else:
        app.config.from_object('config.%sConfig' % config_name.title())
    
    # Initialize extensions
    db.init_app(app)
    cache.init_app(app)
    
    # Register blueprints
    from .auth import auth_bp
    from .api import api_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # CLI commands
    @app.cli.command()
    def init_db():
        db.create_all()
    
    return app
```

---

## Custom Error Pages

```python
@app.errorhandler(404)
def not_found(error):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def server_error(error):
    app.logger.error(error)
    return render_template('errors/500.html'), 500
```

```html
<!-- templates/errors/404.html -->
{% extends "base.html" %}
{% block content %}
    <h1>Page Not Found</h1>
    <a href="/">Go Home</a>
{% endblock %}
```

---

## Production Deployment

### With Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 127.0.0.1:8000 app:app
```

### With Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name example.com;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Systemd Service

```ini
[Unit]
Description=Flask App
After=network.target

[Service]
User=www-data
WorkingDirectory=/app
ExecStart=/app/venv/bin/gunicorn -w 4 app:app

[Install]
WantedBy=multi-user.target
```

---

## Config Management

```python
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DEBUG = False
    SQLALCHEMY_ECHO = False
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev')
    DATABASE_URL = os.environ.get('DATABASE_URL')

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_ECHO = True

class ProductionConfig(Config):
    pass

app = Flask(__name__)
app.config.from_object(os.environ.get('FLASK_ENV', 'development').title() + 'Config')
```

---

**What to read next:** [11-reference-card.md](11-reference-card.md) — Quick lookup reference
"""
    })

    files["11-reference-card.md"] = """# Reference Card: Quick Lookup

## Common Imports & Usage

```python
# Request/response
from flask import request, jsonify, redirect, abort
@app.route('/users/<int:id>')
def user(id):
    name = request.args.get('name')
    method = request.method
    return jsonify({'id': id, 'name': name})

# Context
from flask import g, session, current_app
@app.before_request
def load():
    g.user = session.get('user_id')

# Templates
from flask import render_template
@app.route('/posts')
def posts():
    posts = Post.query.all()
    return render_template('posts.html', posts=posts)

# Blueprints
from flask import Blueprint
bp = Blueprint('api', __name__)
@bp.route('/items')
def items():
    return {'items': [...]}
app.register_blueprint(bp, url_prefix='/api')

# Database (Flask-SQLAlchemy)
from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

# Testing
def test_route():
    client = app.test_client()
    response = client.get('/hello')
    assert response.status_code == 200
```

## Route Patterns

| Pattern | Matches |
|---------|---------|
| `@app.route('/')` | `/` only |
| `@app.route('/users')` | `/users` only |
| `@app.route('/users/<name>')` | `/users/alice` |
| `@app.route('/users/<int:id>')` | `/users/42` |
| `@app.route('/files/<path:path>')` | `/files/path/to/file.txt` |
| `@app.route('/', methods=['POST'])` | POST requests only |
| `@app.route('/', methods=['GET', 'POST'])` | GET or POST |

## Request Object

```python
request.method          # 'GET', 'POST', ...
request.path            # '/hello'
request.full_path       # '/hello?arg=value'
request.args            # ImmutableMultiDict({'arg': 'value'})
request.form            # ImmutableMultiDict({'username': 'alice'})
request.files           # ImmutableMultiDict({'file': FileStorage(...)})
request.get_json()      # Parse JSON body
request.headers         # EnvironHeaders({'User-Agent': '...'})
request.cookies         # {'session_id': 'abc123'}
request.remote_addr     # '192.168.1.1'
request.host            # 'localhost:5000'
```

## Response Types

```python
return 'Hello'                            # 200, text/html
return {'data': 'value'}                  # 200, application/json
return render_template('file.html')       # 200, text/html
return redirect('/new-path')              # 302 redirect
return abort(404)                         # 404 error
return response, 201                      # Custom status code
return response, 201, {'X-Header': 'val'} # With headers
return send_file('file.pdf')              # File download
```

## Decorators

```python
@app.route('/path')                # Register route
@app.before_request                # Before each request
@app.after_request                 # After each request
@app.errorhandler(404)             # Handle 404 errors
@auth.login_required               # Require authentication
@cache.cached(timeout=300)         # Cache 5 minutes
```

## Context Variables

| Variable | Where Available | Notes |
|----------|-----------------|-------|
| `current_app` | App context | The Flask app |
| `request` | Request context | HTTP request |
| `session` | Request context | Encrypted cookies |
| `g` | Request context | Request-scoped storage |

## Common HTTP Status Codes

| Code | Meaning | Usage |
|------|---------|-------|
| 200 | OK | Successful GET/POST |
| 201 | Created | New resource created |
| 204 | No Content | DELETE successful |
| 301 | Moved Permanently | Permanent redirect |
| 302 | Found | Temporary redirect |
| 304 | Not Modified | Cache response |
| 400 | Bad Request | Invalid input |
| 401 | Unauthorized | Authentication required |
| 403 | Forbidden | Permission denied |
| 404 | Not Found | Route doesn't exist |
| 409 | Conflict | Duplicate resource |
| 500 | Server Error | Unhandled exception |

## Flask CLI

```bash
# Run development server
flask run

# Run with custom host/port
flask run --host=0.0.0.0 --port=8000

# Custom script
@app.cli.command()
def my_command():
    print('Custom command')

flask my-command

# Shell (interactive)
flask shell
```

## Common Patterns

```python
# Decorator for access control
def login_required(f):
    @wraps(f)
    def decorated(*a, **k):
        if not g.user: abort(401)
        return f(*a, **k)
    return decorated

# Validate JSON
@app.route('/api/user', methods=['POST'])
def create_user():
    data = request.get_json()
    if not data or not data.get('name'):
        return {'error': 'Name required'}, 400
    ...

# Pagination
@app.route('/items')
def items():
    page = request.args.get('page', 1, type=int)
    items = Item.query.paginate(page, per_page=10)
    return jsonify([i.to_dict() for i in items.items])

# Filter & search
@app.route('/posts')
def search():
    q = request.args.get('q', '')
    posts = Post.query.filter(Post.title.contains(q)).all()
    return jsonify([p.to_dict() for p in posts])
```

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "RuntimeError: Working outside of request context" | Use `with app.test_request_context()` or call from within a route |
| "RuntimeError: Working outside of app context" | Use `with app.app_context()` |
| Session data empty | Check `SECRET_KEY` is set |
| Templates not found | Ensure templates/ folder exists in app root |
| Static files not serving | Use `url_for('static', filename='file.css')` |
| CORS errors | Install Flask-CORS, use `@cross_origin()` |
| 404 on valid route | Check route decorator, spelling, URL pattern |

---

**What to read next:** [00-introduction.md](00-introduction.md) — Back to the start for a second read
"""

    # Write all files
    for filename, content in files.items():
        file_path = os.path.join(guide_dir, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✓ Created {filename}")

    return len(files)

if __name__ == '__main__':
    guide_dir_path = r"c:\Users\91987\Documents\Projects\Understanding unknown repo\flask\guide"
    count = create_guide_files(guide_dir_path)
    print(f"\n✓ Successfully created {count} guide files!")
    print(f"✓ Guide created at: {guide_dir_path}")

# Anatomy of a Flask Application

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

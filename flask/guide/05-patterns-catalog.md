# Patterns Catalog: Reusable Solutions in Flask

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

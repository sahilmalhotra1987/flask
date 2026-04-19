# Reference Card: Quick Lookup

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

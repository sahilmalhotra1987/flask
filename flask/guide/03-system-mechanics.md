# System Mechanics: Request Lifecycle and Error Handling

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

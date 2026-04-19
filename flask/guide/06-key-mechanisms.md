# Key Mechanisms: Context Stack and Request/App Lifecycle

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

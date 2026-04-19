# Hands-On: Building a Flask Application

## Decision Tree: What Are You Trying to Do?

```
What is your goal?
│
├─ Create a new Flask app from scratch?
│   └─ Follow PATH A below
│
├─ Add a route to an existing app?
│   └─ Follow PATH B below
│
├─ Split a large app into Blueprints?
│   └─ Follow PATH C below
│
├─ Add a before/after hook to all requests?
│   └─ Follow PATH D below
│
└─ Write tests for a Flask route?
    └─ Follow PATH E below
```

---

## PATH A: Create a Flask App from Scratch

### Step 1: Install Flask

```bash
pip install flask
# verify:
python -c "import flask; print(flask.__version__)"
```

### Step 2: Create app.py

```python
# app.py
from flask import Flask

app = Flask(__name__)

@app.route("/")
def index():
    return "Hello, World!"

@app.route("/hello/<name>")
def hello(name):
    return f"Hello, {name}!"
```

### Step 3: Run the development server

```bash
flask --app app run
# * Serving Flask app 'app'
# * Debug mode: off
# * Running on http://127.0.0.1:5000

# Enable debug mode (auto-reload on save):
flask --app app run --debug
```

### Step 4: Test it

```bash
curl http://127.0.0.1:5000/
# Hello, World!

curl http://127.0.0.1:5000/hello/Flask
# Hello, Flask!
```

### Correct Result Checklist

- [ ] `flask run` starts without ImportError
- [ ] `GET /` returns 200 with "Hello, World!"
- [ ] `GET /hello/Flask` returns 200 with "Hello, Flask!"
- [ ] Editing `app.py` while `--debug` is on triggers auto-reload

---

## PATH B: Add a Route to an Existing App

### Step 1: Decide the URL pattern and method

```
Pattern examples:
  /items                 → list all items
  /items/<int:id>        → get item by integer id
  /items/<string:slug>   → get item by slug (default converter)
  /files/<path:filename> → filepath with slashes
```

### Step 2: Write the view function

```python
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/items", methods=["GET"])
def list_items():
    items = [{"id": 1, "name": "Widget"}]
    return jsonify(items)                  # returns application/json

@app.route("/items/<int:item_id>", methods=["GET"])
def get_item(item_id):
    return jsonify({"id": item_id, "name": "Widget"})

@app.route("/items", methods=["POST"])
def create_item():
    data = request.get_json()              # parses JSON body
    if not data or "name" not in data:
        return {"error": "name required"}, 400
    return {"id": 2, "name": data["name"]}, 201
```

### Step 3: Verify the URL is registered

```bash
flask --app app routes
# Endpoint      Methods     Rule
# -----------   -------     --------------------
# list_items    GET, HEAD   /items
# get_item      GET, HEAD   /items/<int:item_id>
# create_item   POST        /items
```

### Correct Result Checklist

- [ ] Route appears in `flask routes` output
- [ ] Correct HTTP method enforced (405 for wrong method)
- [ ] URL converter type validated (404 for `/items/abc` when `<int:id>`)

---

## PATH C: Split App into Blueprints

### Step 1: Create a Blueprint module

```
myapp/
├── __init__.py        ← app factory here
├── auth/
│   ├── __init__.py
│   └── views.py       ← auth blueprint
└── api/
    ├── __init__.py
    └── views.py       ← api blueprint
```

```python
# myapp/auth/views.py
from flask import Blueprint

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    return "login page"

@auth_bp.route("/logout")
def logout():
    return "logged out"
```

### Step 2: Register the Blueprint in the app factory

```python
# myapp/__init__.py
from flask import Flask

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev-secret"

    from myapp.auth.views import auth_bp
    app.register_blueprint(auth_bp)

    return app
```

### Step 3: Run with the factory

```bash
flask --app "myapp:create_app" run --debug
```

### Step 4: Verify Blueprint routes

```bash
flask --app "myapp:create_app" routes
# Endpoint        Methods     Rule
# auth.login      GET, POST   /auth/login
# auth.logout     GET, HEAD   /auth/logout
```

### Inside templates: use `url_for("auth.login")` — always prefix with blueprint name.

### Correct Result Checklist

- [ ] All blueprint routes appear in `flask routes` with `auth.` prefix
- [ ] `url_for("auth.login")` generates `/auth/login`
- [ ] Blueprint-specific `before_request` runs only on auth routes

---

## PATH D: Add Request Hooks

```python
from flask import Flask, g, request
import time

app = Flask(__name__)

@app.before_request
def start_timer():
    g.start = time.time()              # g is reset per request

@app.after_request
def log_duration(response):
    duration = time.time() - g.start
    response.headers["X-Duration-Ms"] = f"{duration * 1000:.0f}"
    return response                    # must return response

@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)             # close resources even on error
    if db is not None:
        db.close()

@app.errorhandler(404)
def not_found(e):
    return {"error": "not found"}, 404
```

---

## PATH E: Write Tests for a Flask Route

```python
# tests/test_items.py
import pytest
from myapp import create_app

@pytest.fixture
def app():
    app = create_app()
    app.config.update(TESTING=True, SECRET_KEY="test")
    return app

@pytest.fixture
def client(app):
    return app.test_client()

def test_list_items_returns_200(client):
    resp = client.get("/items")
    assert resp.status_code == 200
    assert resp.is_json

def test_create_item(client):
    resp = client.post("/items", json={"name": "Widget"})
    assert resp.status_code == 201
    assert resp.json["name"] == "Widget"

def test_create_item_missing_name(client):
    resp = client.post("/items", json={})
    assert resp.status_code == 400
```

```bash
# run tests
pytest tests/ -v
```

### Correct Result Checklist

- [ ] `TESTING=True` set so exceptions propagate (not swallowed as 500)
- [ ] `SECRET_KEY` set if session used in tests
- [ ] Each test is independent — no shared state between tests
- [ ] `client.get()` / `client.post()` used (not raw HTTP)

**What to read next:** [05-patterns-catalog.md](05-patterns-catalog.md) — the structural patterns that repeat across Flask applications

# Architecture: Mental Model

---

## What the System Does

This repo is the **Flask framework source code** — not an application built with Flask, but Flask itself. Flask is a lightweight Python web framework that turns a Python function into an HTTP endpoint. It wraps two lower-level Pallets libraries: Werkzeug (HTTP request/response primitives and routing) and Jinja2 (HTML templating). When a developer writes `@app.route("/")` and calls `flask run`, Flask ties together Werkzeug's WSGI server, its URL router, and Jinja2's template engine into a cohesive developer experience. The repo is structured so that the core framework logic lives in `src/flask/`, the example apps are in `examples/`, and the test suite is in `tests/`.

---

## How the Pieces Fit

```
HTTP Request
     |
     v
Werkzeug (WSGI layer)          <-- werkzeug package (external dep)
     |
     v
Flask.wsgi_app()               <-- src/flask/app.py
     |
     +---> Request Context     <-- src/flask/ctx.py
     |       (request, g, session proxies)
     |
     +---> URL Router          <-- werkzeug.routing (via sansio/app.py)
     |
     +---> View Function       <-- user code (or examples/)
     |       (registered via @app.route)
     |
     +---> Response            <-- src/flask/wrappers.py
     |
     v
HTTP Response

Supporting layers:
  src/flask/sansio/        <-- IO-free base classes (shared with Quart)
  src/flask/blueprints.py  <-- modular route grouping
  src/flask/cli.py         <-- `flask run`, `flask shell`, custom commands
  src/flask/sessions.py    <-- signed-cookie session implementation
  src/flask/templating.py  <-- Jinja2 integration + render_template()
  src/flask/globals.py     <-- context-local proxies (request, g, session, current_app)
  src/flask/signals.py     <-- blinker signal hooks (request_started, etc.)
```

---

## Where to Start Reading

**1. `src/flask/app.py`** — The `Flask` class. This is the entry point for everything. It defines `wsgi_app()` (request dispatch), `route()` (the decorator), `make_response()`, and error handling. Reading this file gives you the complete request lifecycle in one place.

**2. `src/flask/ctx.py`** — The `RequestContext` and `AppContext` classes. These explain one of Flask's most misunderstood features: how `request`, `g`, and `session` are thread-safe proxies that only exist inside a pushed context. If you ever hit a "Working outside of request context" error, come here.

**3. `src/flask/sansio/app.py`** — The IO-free base class that `Flask` inherits from. It contains the route registration logic (`add_url_rule`), Blueprint registration, and config loading. The separation exists so that async frameworks like Quart can share the same routing/config logic without the WSGI-specific IO code.

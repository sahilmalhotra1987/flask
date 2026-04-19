# Flask — Framework Guide

## Classification

**Type:** Framework (WSGI web application framework)
**Language:** Python 3.10+
**Version:** 3.2.0.dev
**Core dependency stack:** Werkzeug (routing + WSGI) + Jinja2 (templates) + Click (CLI) + itsdangerous (sessions) + blinker (signals)

---

## Ecosystem Map

```
  ┌─────────────────────────────────────────────────────────────┐
  │                    Flask (this repo)                        │
  │  flask/src/flask/                                           │
  │  ├── Flask class (app.py)  ← central object                 │
  │  ├── Blueprint (blueprints.py) ← modular sub-apps           │
  │  ├── AppContext / ctx.py ← per-request state carrier        │
  │  └── CLI (cli.py) ← flask run / flask shell                 │
  └───────────────┬─────────────────────────────────────────────┘
                  │  produces
                  ▼
        WSGI callable (app object)
                  │  deployed on
       ┌──────────┼──────────────┐
       ▼          ▼              ▼
  Gunicorn    uWSGI          Waitress
  (prod)      (prod)         (prod)

  ┌──────────────────────────────────┐
  │  User builds on top of Flask:    │
  │  Flask-SQLAlchemy (ORM)          │
  │  Flask-Login (auth)              │
  │  Flask-WTF (forms)               │
  │  Flask-Migrate (DB migrations)   │
  └──────────────────────────────────┘

  Replaces / complements:
  Django (batteries-included alternative)
  FastAPI (async-first alternative)
  Bottle (even lighter alternative)
```

---

## The Central Abstraction

**The HTTP request** — every feature of Flask exists to receive an HTTP request, route it to a view function, and return an HTTP response.

---

## Lifecycle Overview

```
1. STARTUP
   Flask(__name__) created → url_map built (werkzeug.routing.Map)
   Blueprints registered → routes merged into url_map
   Config loaded → SECRET_KEY, DEBUG, etc. set

2. REQUEST ENTERS
   WSGI server calls app(environ, start_response)
   AppContext created (holds app + request + session + g)
   Context pushed onto ContextVar (_cv_app)

3. ROUTING
   Werkzeug MapAdapter matches URL → endpoint name resolved
   request.url_rule and request.view_args populated
   Routing exception stored if match fails

4. PROCESSING
   before_request hooks run (may short-circuit)
   View function called with URL args
   Response value returned (str / dict / Response / tuple)

5. FINALIZING
   make_response() converts return value → Response object
   after_request hooks run (can modify response)
   Session saved to cookie (itsdangerous signed)
   request_finished signal sent

6. TEARDOWN
   teardown_request functions run (always, even on error)
   teardown_appcontext functions run
   AppContext popped from ContextVar
   WSGI response body yielded to server
```

---

## Universal Navigation Flow (Applied to Flask)

```
STEP 1: CLASSIFY
  → Framework + Library hybrid
  → Primary expert: "can write a Blueprint, add a before_request hook,
    and debug why a route isn't matching"

STEP 2: ENTRY POINTS
  ├── flask/README.md              ← one-liner + hello world
  ├── flask/pyproject.toml         ← deps (werkzeug, jinja2, click, blinker, itsdangerous)
  ├── flask/src/flask/__init__.py  ← exported public API surface
  ├── flask/src/flask/app.py       ← Flask class, full_dispatch_request()
  └── flask/tests/                 ← shows every feature as a test

STEP 3: CENTRAL ABSTRACTION
  → The HTTP request (born in WSGI environ, dies after response sent)
  → Lifecycle: WSGI call → AppContext push → route → view → response → teardown

STEP 4: PATTERNS
  → Decorator registration (@app.route, @app.before_request)
  → Context proxy pattern (request, g, current_app via ContextVar + LocalProxy)
  → Scaffold inheritance (Flask and Blueprint share Scaffold base)
  → Sansio split (protocol-agnostic logic in sansio/, WSGI glue in app.py)
  → Signal bus (blinker Namespace in signals.py)

STEP 5: GUIDE STRUCTURE
  → Framework type → emphasize anatomy, extension points, patterns
```

---

## Fast Track ★

| File | What you get | Priority |
|---|---|---|
| [02-core-architecture.md](02-core-architecture.md) | How a request travels from WSGI → view → response | ★★★ |
| [01-anatomy.md](01-anatomy.md) | How routes, blueprints, and contexts are structured | ★★★ |
| [03-system-mechanics.md](03-system-mechanics.md) | How routing, hooks, and signals wire together | ★★ |
| [11-reference-card.md](11-reference-card.md) | All decorators, config keys, and CLI commands at a glance | ★★ |

Read those four and you'll have 80% of Flask's mental model.

---

## Repo Structure at a Glance

```
Understanding unknown repo/
├── flask/                  ← Flask framework source (the main subject)
│   ├── src/flask/          ← installable package
│   │   ├── app.py          ← Flask class (WSGI entrypoint)
│   │   ├── sansio/         ← protocol-agnostic core (App, Blueprint, Scaffold)
│   │   ├── ctx.py          ← AppContext (merged app+request context)
│   │   ├── globals.py      ← request, g, current_app proxies
│   │   ├── blueprints.py   ← Blueprint class
│   │   ├── signals.py      ← blinker signal definitions
│   │   └── ...             ← cli, config, sessions, templating, views
│   ├── tests/              ← pytest test suite
│   ├── docs/               ← Sphinx RST documentation
│   └── examples/           ← celery, javascript, tutorial apps
├── concepts/               ← business concept docs (domain analysis)
└── guide/                  ← this guide (you are here)
```

**What to read next:** [01-anatomy.md](01-anatomy.md) — dissects routes, blueprints, and the AppContext in detail

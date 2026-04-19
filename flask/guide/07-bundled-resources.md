# Bundled Resources: Files, Directories, and Roles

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

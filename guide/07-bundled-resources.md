# Resource Map

## Directory Map

```
Understanding unknown repo/
│
├── flask/                          ← Flask framework source tree
│   │
│   ├── src/flask/                  ← installable Python package
│   │   ├── __init__.py             ← public API (all public exports)
│   │   ├── __main__.py             ← python -m flask entry point
│   │   ├── app.py                  ← Flask class: WSGI + dispatch + run
│   │   ├── blueprints.py           ← Blueprint (WSGI-aware layer)
│   │   ├── cli.py                  ← flask CLI: run, shell, routes
│   │   ├── config.py               ← Config dict + ConfigAttribute descriptor
│   │   ├── ctx.py                  ← AppContext (merged app+request context)
│   │   ├── debughelpers.py         ← FormDataRoutingRedirect + debug utils
│   │   ├── globals.py              ← request, g, session, current_app proxies
│   │   ├── helpers.py              ← url_for, redirect, abort, flash, send_file
│   │   ├── logging.py              ← create_logger() helper
│   │   ├── sessions.py             ← SecureCookieSession + SessionInterface
│   │   ├── signals.py              ← blinker signal definitions
│   │   ├── templating.py           ← Jinja2 Environment + render_template
│   │   ├── testing.py              ← FlaskClient + FlaskCliRunner
│   │   ├── typing.py               ← type aliases (ResponseReturnValue, etc.)
│   │   ├── views.py                ← View + MethodView base classes
│   │   ├── wrappers.py             ← Request + Response (extend Werkzeug)
│   │   ├── json/                   ← JSON provider + tag serializer
│   │   │   ├── __init__.py         ← dumps, loads, jsonify
│   │   │   ├── provider.py         ← DefaultJSONProvider (pluggable)
│   │   │   └── tag.py              ← TaggedJSONSerializer for sessions
│   │   └── sansio/                 ← protocol-agnostic core
│   │       ├── app.py              ← App class: routing, hooks, config (no WSGI)
│   │       ├── blueprints.py       ← SansioBlueprint: registration logic
│   │       ├── scaffold.py         ← Scaffold base: shared decorator methods
│   │       └── README.md           ← explains the sansio split
│   │
│   ├── tests/                      ← pytest test suite (84 Python files)
│   │   ├── conftest.py             ← fixtures: app, client, app_ctx, req_ctx
│   │   ├── test_basic.py           ← core app behavior tests
│   │   ├── test_blueprints.py      ← blueprint registration and routing
│   │   ├── test_appctx.py          ← AppContext push/pop/lifecycle
│   │   ├── test_reqctx.py          ← request context behavior
│   │   ├── test_config.py          ← config loading all methods
│   │   ├── test_cli.py             ← CLI commands and runner
│   │   ├── test_signals.py         ← signal firing verification
│   │   ├── test_templating.py      ← Jinja2 integration
│   │   ├── test_views.py           ← View / MethodView classes
│   │   ├── test_json.py            ← JSON provider + jsonify
│   │   ├── test_sessions.py        ← session interface
│   │   ├── test_testing.py         ← FlaskClient behavior
│   │   ├── static/                 ← static files for test_basic
│   │   ├── templates/              ← Jinja2 templates used in tests
│   │   ├── test_apps/              ← complete mini Flask apps for tests
│   │   └── type_check/             ← mypy / pyright type-only tests
│   │
│   ├── docs/                       ← Sphinx RST documentation
│   │   ├── conf.py                 ← Sphinx config
│   │   ├── api.rst                 ← full public API reference
│   │   ├── quickstart.rst          ← quickstart guide
│   │   ├── blueprints.rst          ← Blueprint guide
│   │   ├── appcontext.rst          ← AppContext guide
│   │   ├── reqcontext.rst          ← request context guide
│   │   ├── config.rst              ← config guide
│   │   ├── lifecycle.rst           ← request lifecycle diagram
│   │   ├── signals.rst             ← signals reference
│   │   ├── views.rst               ← View / MethodView guide
│   │   ├── async-await.rst         ← async support guide
│   │   ├── testing.rst             ← testing guide
│   │   ├── patterns/               ← per-pattern how-to docs
│   │   ├── deploying/              ← deployment guides
│   │   └── tutorial/               ← step-by-step blog tutorial
│   │
│   ├── examples/                   ← working example applications
│   │   ├── tutorial/               ← Flaskr blog (from docs/tutorial)
│   │   ├── javascript/             ← fetch API + SSE example
│   │   └── celery/                 ← background tasks with Celery
│   │
│   ├── .github/
│   │   ├── workflows/              ← GitHub Actions CI
│   │   └── ISSUE_TEMPLATE/         ← bug/feature issue templates
│   │
│   ├── pyproject.toml              ← package config, deps, tox, ruff, mypy
│   ├── CHANGES.rst                 ← full changelog (version history)
│   ├── uv.lock                     ← locked dependency versions
│   ├── .pre-commit-config.yaml     ← pre-commit hooks (ruff, codespell)
│   └── .readthedocs.yaml           ← ReadTheDocs build config
│
├── concepts/                       ← business concept documentation (non-code)
│   ├── 00-business-overview.md
│   ├── 01-domain-concepts.md
│   └── ...
│
└── guide/                          ← this expert guide (you are here)
```

---

## Resource Role Table

| Directory / File | What it contains | Who reads it | When |
|---|---|---|---|
| `src/flask/__init__.py` | All public exports | Users importing flask | Every request startup |
| `src/flask/app.py` | Flask class, WSGI entry, dispatch | Framework internals | Per request |
| `src/flask/sansio/app.py` | App class sans WSGI (routing, hooks) | Inherited by Flask | Startup + per request |
| `src/flask/sansio/scaffold.py` | Shared decorator methods for Flask + Blueprint | Inherited by both | Startup |
| `src/flask/ctx.py` | AppContext lifecycle | Framework internals | Per request |
| `src/flask/globals.py` | request, g, session, current_app proxies | Users in view functions | Per attribute access |
| `src/flask/blueprints.py` | Blueprint class | Users building modular apps | At registration time |
| `src/flask/signals.py` | 10 blinker signal objects | Extensions, monitoring code | Per event |
| `src/flask/sessions.py` | SecureCookieSession, SessionInterface | Framework + custom session backends | Per request |
| `src/flask/templating.py` | Jinja2 Environment, render_template | View functions | Per template render |
| `src/flask/testing.py` | FlaskClient, FlaskCliRunner | Test code | Test execution |
| `src/flask/views.py` | View, MethodView | Users with REST APIs | At route registration |
| `src/flask/json/` | jsonify, JSON provider | View functions returning JSON | Per JSON response |
| `tests/` | pytest test suite | Developers, CI | On commit |
| `docs/` | Sphinx RST docs | ReadTheDocs, developers | Reference |
| `examples/` | Complete working apps | Developers learning Flask | Reference |
| `pyproject.toml` | Package metadata, deps, tooling config | pip, tox, ruff, mypy | Build/install time |

---

## Key File Summaries

| File | One-line role |
|---|---|
| `src/flask/app.py` | The `Flask` class: WSGI callable, dispatch pipeline, test helpers |
| `src/flask/sansio/app.py` | `App` class: routing, hooks, config, JSON provider (no WSGI) |
| `src/flask/sansio/scaffold.py` | `Scaffold`: `@route`, `@before_request`, `@errorhandler` decorators |
| `src/flask/ctx.py` | `AppContext`: per-request state container; push/pop lifecycle |
| `src/flask/globals.py` | `request`, `g`, `session`, `current_app` via `ContextVar` + `LocalProxy` |
| `src/flask/sessions.py` | itsdangerous-based signed cookie session implementation |
| `src/flask/signals.py` | 10 named blinker signals for lifecycle observability |
| `src/flask/cli.py` | `flask run`, `flask shell`, `flask routes` via Click |
| `src/flask/wrappers.py` | `Request`/`Response` extending Werkzeug with Flask specifics |
| `tests/conftest.py` | `app`, `client`, `app_ctx`, `req_ctx` fixtures for all tests |

---

## "Where Does X Go?" Decision Tree

```
I need to add...
│
├─ A new HTTP endpoint?
│   → src/flask/ is the framework — add to YOUR app, not here
│   → In your app: @app.route() or @blueprint.route()
│
├─ A new built-in Flask decorator (e.g., new hook type)?
│   → src/flask/sansio/scaffold.py  (shared by Flask + Blueprint)
│
├─ A new default config key?
│   → src/flask/app.py Flask.default_config dict
│
├─ A new blinker signal?
│   → src/flask/signals.py  (add to _signals Namespace)
│
├─ A new CLI command for flask itself?
│   → src/flask/cli.py  (add to cli group)
│
├─ A new test for existing behavior?
│   → tests/test_<feature>.py  (matching existing test file)
│
├─ A new example application?
│   → examples/<name>/  (with its own pyproject.toml)
│
└─ A new deployment guide?
    → docs/deploying/<provider>.rst
```

**What to read next:** [08-advanced-workflow.md](08-advanced-workflow.md) — testing workflow, CI pipeline, and optimization cycle

# Backend Style Guide

Extracted from `flask/src/flask/` and `flask/tests/`. Every example below comes verbatim from those files.

---

## 1. Naming Conventions

### Variables and Parameters — snake_case throughout

```python
# flask/src/flask/sansio/blueprints.py
url_prefix = self.options.get("url_prefix")
first_registration: bool
subdomain = self.options.get("subdomain")
```

### Function Names — snake_case

```python
# flask/src/flask/logging.py
def has_level_handler(logger: logging.Logger) -> bool: ...
def create_logger(app: App) -> logging.Logger: ...

# flask/src/flask/helpers.py
def get_debug_flag() -> bool: ...
def get_load_dotenv(default: bool = True) -> bool: ...
```

### Class Names — PascalCase

```python
# flask/src/flask/sansio/scaffold.py
class Scaffold: ...

# flask/src/flask/sansio/blueprints.py
class BlueprintSetupState: ...

# flask/src/flask/config.py
class ConfigAttribute(t.Generic[T]): ...
class Config(dict): ...

# flask/src/flask/debughelpers.py
class UnexpectedUnicodeError(AssertionError, UnicodeError): ...
class DebugFilesKeyError(KeyError, AssertionError): ...
class FormDataRoutingRedirect(AssertionError): ...
```

### Private Names — single underscore prefix for internal/private items

```python
# flask/src/flask/sansio/scaffold.py
_sentinel = object()   # module-level private sentinel

# flask/src/flask/sansio/app.py
self._got_first_request = False   # private instance attribute

# flask/src/flask/globals.py
_cv_app: ContextVar[AppContext] = ContextVar("flask.app_ctx")  # private module-level

# flask/tests/conftest.py
@pytest.fixture(scope="session", autouse=True)
def _standard_os_environ(): ...      # private fixture (leading underscore)

@pytest.fixture(autouse=True)
def _reset_os_environ(monkeypatch, _standard_os_environ): ...
```

Dunder names (`__name__`, `__init__`, `__getattr__`) are used only for Python special methods, not for application-level privacy.

### Constants — UPPER_SNAKE_CASE for config keys; TypeVar names use a `T_` prefix pattern

```python
# flask/src/flask/app.py  — config key constants
"SECRET_KEY", "TESTING", "PERMANENT_SESSION_LIFETIME", "SERVER_NAME"

# flask/src/flask/sansio/scaffold.py  — TypeVar naming convention
T_after_request = t.TypeVar("T_after_request", bound=ft.AfterRequestCallable[t.Any])
T_before_request = t.TypeVar("T_before_request", bound=ft.BeforeRequestCallable)
T_error_handler = t.TypeVar("T_error_handler", bound=ft.ErrorHandlerCallable)
T_route = t.TypeVar("T_route", bound=ft.RouteCallable)

# Short single-letter TypeVars also used
F = t.TypeVar("F", bound=t.Callable[..., t.Any])
T = t.TypeVar("T")
```

### Module/File Names — snake_case; lowercase with underscores

```
app.py, blueprints.py, debughelpers.py, json/provider.py, json/tag.py
test_basic.py, test_blueprints.py, test_user_error_handler.py
```

---

## 2. Import Style

### Ordering — stdlib → third-party → local; each group separated by a blank line

From `flask/src/flask/app.py` (representative real block):

```python
from __future__ import annotations

import collections.abc as cabc
import inspect
import os
import sys
import typing as t
import weakref
from datetime import timedelta
from functools import update_wrapper
from inspect import iscoroutinefunction
from itertools import chain
from types import TracebackType
from urllib.parse import quote as _url_quote

import click
from werkzeug.datastructures import Headers
from werkzeug.datastructures import ImmutableDict
from werkzeug.exceptions import BadRequestKeyError
from werkzeug.exceptions import HTTPException
from werkzeug.routing import BuildError
from werkzeug.routing import MapAdapter

from . import cli
from . import typing as ft
from .ctx import AppContext
from .globals import _cv_app
from .globals import app_ctx
from .helpers import get_debug_flag
from .sansio.app import App
```

### Style — almost exclusively `from x import y` (one name per line, never `import x as y` except for stdlib aliases like `import typing as t` and `import collections.abc as cabc`)

```python
# stdlib aliased at module level
import typing as t
import collections.abc as cabc

# third-party: individual names imported one per line
from werkzeug.exceptions import HTTPException
from werkzeug.routing import BuildError

# local: relative imports, one name per line
from .globals import current_app
from .globals import request
```

### `__future__` imports — `from __future__ import annotations` is present in every source file under `src/flask/`

```python
# flask/src/flask/app.py, flask/src/flask/logging.py, etc.
from __future__ import annotations
```

### TYPE_CHECKING guard — used consistently to avoid circular imports at runtime

```python
# flask/src/flask/app.py
if t.TYPE_CHECKING:  # pragma: no cover
    from _typeshed.wsgi import StartResponse
    from _typeshed.wsgi import WSGIEnvironment
    from .testing import FlaskClient
    from .testing import FlaskCliRunner
    from .typing import HeadersValue
```

---

## 3. Type Annotations

Type annotations are used **fully and consistently** throughout all source files. The `X | Y` union syntax (Python 3.10+) is standard — `Optional[X]` is not used; `X | None` is preferred instead.

### Function signatures — parameters and return types both annotated

```python
# flask/src/flask/logging.py
def has_level_handler(logger: logging.Logger) -> bool:
    ...

def create_logger(app: App) -> logging.Logger:
    ...
```

```python
# flask/src/flask/helpers.py
def get_load_dotenv(default: bool = True) -> bool:
    ...

def open_resource(
    self, resource: str, mode: str = "rb", encoding: str | None = None
) -> t.IO[t.AnyStr]:
    ...
```

### `X | None` — used, not `Optional[X]`

```python
# flask/src/flask/sansio/app.py
secret_key = ConfigAttribute[str | bytes | None]("SECRET_KEY")

def __init__(
    self,
    static_url_path: str | None = None,
    static_folder: str | os.PathLike[str] | None = "static",
    static_host: str | None = None,
    instance_path: str | None = None,
    root_path: str | None = None,
) -> None:
```

### Union types — `X | Y` syntax (not `Union[X, Y]`), except in older compatibility type aliases in `typing.py`

```python
# flask/src/flask/typing.py  — complex unions kept as t.Union for clarity
ResponseValue = t.Union[
    "Response",
    str,
    bytes,
    list[t.Any],
    t.Mapping[str, t.Any],
    ...
]
HeaderValue = str | list[str] | tuple[str, ...]
```

### Class-level annotations

```python
# flask/src/flask/sansio/app.py
default_config: dict[str, t.Any]
response_class: type[Response]
json_provider_class: type[JSONProvider] = DefaultJSONProvider
jinja_options: dict[str, t.Any] = {}
test_client_class: type[FlaskClient] | None = None
```

### `@t.overload` — used for functions with multiple call signatures

```python
# flask/src/flask/helpers.py
@t.overload
def stream_with_context(
    generator_or_function: t.Iterator[t.AnyStr],
) -> t.Iterator[t.AnyStr]: ...

@t.overload
def stream_with_context(
    generator_or_function: t.Callable[..., t.Iterator[t.AnyStr]],
) -> t.Callable[[t.Iterator[t.AnyStr]], t.Iterator[t.AnyStr]]: ...
```

---

## 4. Docstring Style

### Format — reStructuredText (`:param name:`, `:meth:`, `:class:`, `:data:`, `:attr:`, `:doc:`, `.. versionadded::`, `.. versionchanged::`)

### Coverage — all public classes, all public methods, most module-level functions

```python
# flask/src/flask/logging.py — module-level function
def has_level_handler(logger: logging.Logger) -> bool:
    """Check if there is a handler in the logging chain that will handle the
    given logger's :meth:`effective level <~logging.Logger.getEffectiveLevel>`.
    """
```

```python
# flask/src/flask/logging.py — another example with cross-references
def create_logger(app: App) -> logging.Logger:
    """Get the Flask app's logger and configure it if needed.

    The logger name will be the same as
    :attr:`app.import_name <flask.Flask.name>`.

    When :attr:`~flask.Flask.debug` is enabled, set the logger level to
    :data:`logging.DEBUG` if it is not set.

    If there is no handler for the logger's effective level, add a
    :class:`~logging.StreamHandler` for
    :func:`~flask.logging.wsgi_errors_stream` with a basic format.
    """
```

```python
# flask/src/flask/sansio/app.py — class docstring with :param: blocks
class App(Scaffold):
    """The flask object implements a WSGI application and acts as the central
    object.  ...

    :param import_name: the name of the application package
    :param static_url_path: can be used to specify a different path for the
                            static files on the web.
    :param static_folder: The folder with static files that is served at
        ``static_url_path``. ...
    ...
    .. versionadded:: 0.7
       The `static_url_path`, `static_folder`, and `template_folder`
       parameters were added.
    """
```

### Instance attribute documentation — `#:` comment immediately above the attribute (Sphinx autodoc convention)

```python
# flask/src/flask/sansio/app.py
#: The class of the object assigned to :attr:`aborter`, created by
#: :meth:`create_aborter`. ...
#:
#: .. versionadded:: 2.2
aborter_class = Aborter

#: The class that is used for the Jinja environment.
#:
#: .. versionadded:: 0.11
jinja_environment = Environment
```

### Short inline docstrings also used for properties and simple methods

```python
# flask/src/flask/sansio/app.py
@cached_property
def name(self) -> str:
    """The name of the application.  This is usually the import name
    with the difference that it's guessed from the run file if the
    import name is main. ...
    """
```

---

## 5. Error Handling Patterns

### Custom exception classes — inherit from both a domain base (`AssertionError`, `KeyError`) and a Python built-in; names are PascalCase descriptive nouns

```python
# flask/src/flask/debughelpers.py
class UnexpectedUnicodeError(AssertionError, UnicodeError):
    """Raised in places where we want some better error reporting for
    unexpected unicode or binary data.
    """

class DebugFilesKeyError(KeyError, AssertionError):
    def __init__(self, request: Request, key: str) -> None:
        ...
        self.msg = "".join(buf)

    def __str__(self) -> str:
        return self.msg

class FormDataRoutingRedirect(AssertionError):
    """This exception is raised in debug mode if a routing redirect
    would cause the browser to drop the method or body. ...
    """
```

### `flask.abort()` usage — called directly in view functions and blueprints

```python
# flask/tests/test_blueprints.py
@frontend.route("/frontend-no")
def frontend_no():
    flask.abort(403)
```

### `@app.errorhandler` / `@blueprint.errorhandler` — decorator pattern, handler receives the exception instance

```python
# flask/tests/test_blueprints.py
@frontend.errorhandler(403)
def frontend_forbidden(e):
    return "frontend says no", 403

@app.errorhandler(403)
def app_forbidden(e):
    return "application itself says no", 403
```

### `try/except` — specific exception types caught, not broad `except Exception`

```python
# flask/src/flask/ctx.py
def __getattr__(self, name: str) -> t.Any:
    try:
        return self.__dict__[name]
    except KeyError:
        raise AttributeError(name) from None
```

### `ValueError` / `RuntimeError` raised directly for programmer errors

```python
# flask/src/flask/sansio/app.py
if self._got_first_request:
    raise AssertionError(
        f"The setup method '{f_name}' can no longer be called"
        " on the application. ..."
    )

# flask/src/flask/app.py
if not self.has_static_folder:
    raise RuntimeError("'static_folder' must be set to serve static_files.")
```

### `# type: ignore` — used sparingly, only where mypy/pyright cannot resolve a type correctly

```python
# flask/src/flask/app.py
return update_wrapper(wrapper, f)  # type: ignore[return-value]
return cls(self, self.response_class, use_cookies=use_cookies, **kwargs)  # type: ignore
```

---

## 6. Flask-Specific Patterns

### Blueprint definition — `Blueprint(name, __name__, url_prefix=...)`, assigned to module-level `bp`

```python
# flask/examples/tutorial/flaskr/auth.py
from flask import Blueprint
bp = Blueprint("auth", __name__, url_prefix="/auth")
```

### Blueprint registration — via `app.register_blueprint()` in the app factory

```python
# flask/examples/tutorial/flaskr/__init__.py
from . import auth
from . import blog

app.register_blueprint(auth.bp)
app.register_blueprint(blog.bp)
app.add_url_rule("/", endpoint="index")
```

### App factory pattern (`create_app`) — standard; `init_app` called on extensions inside the factory

```python
# flask/examples/tutorial/flaskr/__init__.py
def create_app(test_config=None):
    """Create and configure an instance of the Flask application."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(SECRET_KEY="dev", DATABASE=...)

    if test_config is None:
        app.config.from_pyfile("config.py", silent=True)
    else:
        app.config.update(test_config)

    from . import db
    db.init_app(app)   # <-- init_app pattern

    from . import auth, blog
    app.register_blueprint(auth.bp)
    app.register_blueprint(blog.bp)
    return app
```

### `g` object usage — stores per-request state, accessed by attribute

```python
# flask/examples/tutorial/flaskr/auth.py
@bp.before_app_request
def load_logged_in_user():
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
    else:
        g.user = get_db().execute("SELECT * FROM user WHERE id = ?", (user_id,)).fetchone()
```

### `@blueprint.route` — used in blueprints (not `@app.route`), with `methods` as tuple or list

```python
# flask/examples/tutorial/flaskr/auth.py
@bp.route("/register", methods=("GET", "POST"))
def register():
    ...
```

### `current_app` vs direct `app` reference — `current_app` is the standard proxy used inside request/app context; direct `app` only in the factory or tests

```python
# flask/src/flask/views.py
from .globals import current_app
from .globals import request
```

### Config access — `self.config["KEY"]` (dict-style) in source; `app.config.update(...)` and `app.config.from_mapping(...)` in factories

```python
# flask/src/flask/app.py
self.config["SERVER_NAME"]
self.config.get("SERVER_NAME")

# flask/examples/tutorial/flaskr/__init__.py
app.config.from_mapping(SECRET_KEY="dev", DATABASE=os.path.join(...))
app.config.from_pyfile("config.py", silent=True)
```

---

## 7. Test Patterns

### Fixture scope — function-scoped by default; session-scoped only for env setup

```python
# flask/tests/conftest.py
@pytest.fixture(scope="session", autouse=True)   # session-scoped, autouse
def _standard_os_environ(): ...

@pytest.fixture(autouse=True)                     # function-scoped, autouse
def _reset_os_environ(monkeypatch, _standard_os_environ): ...

@pytest.fixture                                   # function-scoped (default)
def app(): ...

@pytest.fixture
def client(app):
    return app.test_client()
```

### `conftest.py` structure — defines `app`, `app_ctx`, `req_ctx`, `client`, and infrastructure fixtures (leak detector, env reset)

```python
# flask/tests/conftest.py
@pytest.fixture
def app():
    app = Flask("flask_test", root_path=os.path.dirname(__file__))
    app.config.update(
        TESTING=True,
        SECRET_KEY="test key",
    )
    return app

@pytest.fixture
def app_ctx(app):
    with app.app_context() as ctx:
        yield ctx

@pytest.fixture
def client(app):
    return app.test_client()
```

### `test_client` setup — retrieved from `app.test_client()` in a `client` fixture, then passed to tests

```python
# flask/examples/tutorial/tests/conftest.py
@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()
```

### Assertion style — plain `assert` throughout (no `unittest.TestCase`)

```python
# flask/tests/test_blueprints.py
assert client.get("/frontend-no").data == b"frontend says no"
assert client.get("/backend-no").data == b"backend says no"

# flask/tests/test_basic.py
assert sorted(rv.allow) == ["GET", "HEAD", "OPTIONS", "POST"]
assert rv.data == b""
```

### `pytest.mark.parametrize` — used for input validation tests

```python
# flask/examples/tutorial/tests/test_auth.py
@pytest.mark.parametrize(
    ("username", "password", "message"),
    (
        ("", "", b"Username is required."),
        ("a", "", b"Password is required."),
        ("test", "test", b"already registered"),
    ),
)
def test_register_validate_input(client, username, password, message):
    response = client.post(
        "/auth/register", data={"username": username, "password": password}
    )
    assert message in response.data
```

### `pytest.raises` — used for exception tests

```python
# flask/tests/test_user_error_handler.py
with pytest.raises(TypeError) as exc_info:
    app.register_error_handler(CustomException(), None)
assert "CustomException() is an instance, not a class." in str(exc_info.value)
```

### Test function naming — `test_<what_is_being_tested>` in snake_case; descriptive and specific

```
test_options_work
test_options_on_multiple_rules
test_method_route
test_error_handler_no_match
test_blueprint_specific_error_handling
```

### Helper classes in conftest — used to group related client actions (not a fixture itself, but returned by one)

```python
# flask/examples/tutorial/tests/conftest.py
class AuthActions:
    def __init__(self, client):
        self._client = client

    def login(self, username="test", password="test"):
        return self._client.post(
            "/auth/login", data={"username": username, "password": password}
        )

    def logout(self):
        return self._client.get("/auth/logout")

@pytest.fixture
def auth(client):
    return AuthActions(client)
```

---

## 8. Logging Patterns

### Logger access — `app.logger` (a `logging.Logger` instance, same name as `app.name`)

```python
# flask/tests/test_logging.py
def test_logger(app):
    assert app.logger.name == "flask_test"
    assert app.logger.level == logging.NOTSET
    assert app.logger.handlers == [default_handler]
```

### Log level in debug mode — automatically set to `logging.DEBUG`

```python
# flask/src/flask/logging.py
def create_logger(app: App) -> logging.Logger:
    logger = logging.getLogger(app.name)
    if app.debug and not logger.level:
        logger.setLevel(logging.DEBUG)
    if not has_level_handler(logger):
        logger.addHandler(default_handler)
    return logger
```

### Default log format — `[%(asctime)s] %(levelname)s in %(module)s: %(message)s`

```python
# flask/src/flask/logging.py
default_handler = logging.StreamHandler(wsgi_errors_stream)
default_handler.setFormatter(
    logging.Formatter("[%(asctime)s] %(levelname)s in %(module)s: %(message)s")
)
```

### Output stream — `wsgi.errors` during requests, `sys.stderr` otherwise (via `wsgi_errors_stream` proxy)

```python
# flask/src/flask/logging.py
@LocalProxy
def wsgi_errors_stream() -> t.TextIO:
    if request:
        return request.environ["wsgi.errors"]
    return sys.stderr
```

### Levels used in tests — `logging.DEBUG`, `logging.NOTSET`, `logging.ERROR` observed; `app.logger.error("test")` called in view

```python
# flask/tests/test_logging.py
@app.route("/")
def index():
    app.logger.error("test")
    return ""
```

---

## 9. Formatter/Linter Config

Source: `flask/pyproject.toml`

| Setting | Value |
|---|---|
| Linter | **ruff** (replaces flake8/isort/pyupgrade) |
| Type checkers | **mypy** (strict) + **pyright** (basic) |
| Python target | `>=3.10` |
| Line length | **not explicitly set** (ruff default is 88) |
| Quote style | **not enforced by ruff** (double quotes observed in source) |
| Import sorting | `force-single-line = true`, `order-by-type = false` (one import per line) |
| Fix on save | `fix = true`, `show-fixes = true` |

### Enabled ruff rule sets

```toml
[tool.ruff.lint]
select = [
    "B",  # flake8-bugbear
    "E",  # pycodestyle error
    "F",  # pyflakes
    "I",  # isort
    "UP", # pyupgrade
    "W",  # pycodestyle warning
]
```

### isort configuration

```toml
[tool.ruff.lint.isort]
force-single-line = true
order-by-type = false
```

### mypy configuration (strict mode)

```toml
[tool.mypy]
python_version = "3.10"
files = ["src", "tests/type_check"]
strict = true
```

### Pre-commit — enforced via `.pre-commit-config.yaml`; tox `style` env runs `pre-commit run --all-files`

---

## 10. Comment Style

### Inline comments — used sparingly, only to explain non-obvious logic

```python
# flask/src/flask/sansio/scaffold.py
# a singleton sentinel value for parameter defaults
_sentinel = object()

# flask/src/flask/app.py
# tracks internally if the application already handled at least one request.
self._got_first_request = False
```

### Block comments — short explanatory sentences above the code they describe; full sentences with periods

```python
# flask/src/flask/app.py
# Need at least SERVER_NAME to match/build outside a request.
if self.config["SERVER_NAME"] is not None:
    ...

# reset the first request information if the development server
# reset normally.  This makes it possible to restart the server
# without reloader and that stuff from an interactive shell.
self._got_first_request = False
```

### `# pragma: no cover` — applied to `if t.TYPE_CHECKING:` blocks to exclude them from coverage

```python
# flask/src/flask/app.py
if t.TYPE_CHECKING:  # pragma: no cover
    from _typeshed.wsgi import StartResponse
    ...
```

### `# type: ignore[code]` — narrow suppressions with the specific mypy error code always provided

```python
# flask/src/flask/app.py
return update_wrapper(wrapper, f)  # type: ignore[return-value]
default_handler = logging.StreamHandler(wsgi_errors_stream)  # type: ignore
```

### `#:` attribute comments — Sphinx-style attribute documentation (see Section 4)

```python
# flask/src/flask/sansio/app.py
#: The class of the object assigned to :attr:`aborter`.
#:
#: .. versionadded:: 2.2
aborter_class = Aborter
```

### Test file docstrings — short one-line strings on test functions when extra context is helpful

```python
# flask/tests/test_basic.py
def test_provide_automatic_options_attr_disable(
    app: flask.Flask, client: FlaskClient
) -> None:
    """Automatic options can be disabled by the view func attribute."""
```

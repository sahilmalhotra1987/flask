# TODO / FIXME / HACK Inventory

## Summary

| Metric | Count |
|---|---|
| Explicit `# TODO` comments | 0 |
| Explicit `# FIXME` comments | 0 |
| Explicit `# HACK` comments | 0 |
| Explicit `# XXX` comments | 0 |
| Explicit `# KLUDGE` / `# TEMP` comments | 0 |
| `# noqa` suppressions (linter silencing) | 5 |
| `# type: ignore` suppressions (type-checker silencing) | 89 |
| `warnings.warn(DeprecationWarning)` calls (in-code debt markers) | 2 |
| Documented `.. deprecated::` RST markers in docstrings | 1 |

**The explicit TODO/FIXME count is zero.** Flask enforces a pre-commit hook (`.pre-commit-config.yaml`) that likely prevents raw TODO markers from being committed. Debt is instead expressed through suppression comments (`type: ignore`) and formal deprecation notices.

---

## By Type

### `# type: ignore` Suppressions (89 total)

These are the primary machine-readable debt signal in this codebase. They indicate places where the type system cannot verify correctness.

| File | Count | Primary reason |
|---|---|---|
| `src/flask/app.py` | 19 | Return-type coercion in `make_response`, union-attr on optional adapters, ensure_sync wrapper returns |
| `src/flask/sessions.py` | 10 | `app.config["KEY"]` returns `Any` — 8 identical `[no-any-return]` suppressions |
| `src/flask/sansio/app.py` | 5 | Config dict key access returns `Any` |
| `src/flask/helpers.py` | 7 | `send_file` return path, `_CollectErrors.errors` union |
| `src/flask/cli.py` | 7 | Click override return types, `sys.exc_info()[2].tb_next` nullable |
| `src/flask/ctx.py` | 4 | Session type narrowing |
| `src/flask/sansio/blueprints.py` | 3 | `BlueprintSetupState` attribute access |
| `src/flask/testing.py` | 3 | Werkzeug base class overrides |
| `src/flask/blueprints.py` | 2 | Sentinel default value typing |
| `src/flask/sansio/scaffold.py` | 1 | `add_url_rule` method resolution |

### `# noqa` Suppressions (5 total)

| File | Line | Code | Reason |
|---|---|---|---|
| `src/flask/blueprints.py` | 11 | `noqa` | Re-export: `BlueprintSetupState as BlueprintSetupState` |
| `src/flask/cli.py` | 497 | `noqa: F401` | `import dotenv` — unused import used for side-effect detection |
| `src/flask/cli.py` | 810 | `noqa: F401` | `import cryptography` — unused import for availability check |
| `src/flask/helpers.py` | 680 | `noqa: F821` | `BaseExceptionGroup` undefined in Python < 3.11 |
| `src/flask/typing.py` | 7–9 | `noqa: F401` | TYPE_CHECKING re-exports |

---

## By File — Files With Most Debt Markers

### `src/flask/app.py` — 19 `type: ignore`

| Line | Suppression | Context |
|---|---|---|
| 92 | `[return-value]` | `update_wrapper` return type |
| 106 | `[return-value]` | `update_wrapper` return type |
| 362 | (bare) | `send_static_file` lambda in URL rule |
| 390 | `[no-any-return]` | `ConfigAttribute.__get__` |
| 584 | `[misc]` | `raise request.routing_exception` — union type |
| 809 | (bare) | `test_request_context` classmethod return |
| 828 | (bare) | `test_request_context` instance return |
| 863 | `[no-any-return]` | `ensure_sync(handler)(e)` |
| 895 | `[no-any-return]` | `ensure_sync(handler)(e)` |
| 980 | `[assignment]` | `req.url_rule` narrowing |
| 989 | `[assignment]` | `req.view_args` narrowing |
| 990 | `[no-any-return]` | `ensure_sync(view_functions[...])(**view_args)` |
| 1060 | `[union-attr]` | `ctx.url_adapter.allowed_methods()` |
| 1205 | `[union-attr]` | `url_adapter.build()` |
| 1290 | `[misc]` | `rv, status, headers = rv` tuple unpack |
| 1296 | `[assignment,misc]` | `rv, status = rv` tuple unpack |
| 1322 | `[arg-type]` | `headers` arg to Response constructor |
| 1332 | `[arg-type]` | `rv` arg to Response constructor |
| 1390 | `[no-any-return]` | Callable WSGI return |

### `src/flask/sessions.py` — 10 `type: ignore`

| Line | Suppression | Pattern |
|---|---|---|
| 30 | `[no-any-return]` | `self.get("_permanent", False)` |
| 173 | `[no-any-return]` | `app.config["SESSION_COOKIE_NAME"]` |
| 185 | `[no-any-return]` | `app.config["SESSION_COOKIE_DOMAIN"]` |
| 193 | `[no-any-return]` | `app.config["SESSION_COOKIE_PATH"]` |
| 200 | `[no-any-return]` | `app.config["SESSION_COOKIE_HTTPONLY"]` |
| 206 | `[no-any-return]` | `app.config["SESSION_COOKIE_SECURE"]` |
| 213 | `[no-any-return]` | `app.config["SESSION_COOKIE_SAMESITE"]` |
| 221 | `[no-any-return]` | `app.config["SESSION_COOKIE_PARTITIONED"]` |
| 314 | `[arg-type]` | `keys` type in serializer |
| 373 | `[union-attr]` | `get_signing_serializer(app)` nullable |

---

## High-Priority Items (Bug / Security / Performance Risk)

### 1. Incorrect `stacklevel` in Deprecation Warning
**File:** `src/flask/app.py:1007`  
**Severity:** BUG  
**Detail:** `warnings.warn(..., DeprecationWarning, stacklevel=1)` points the warning at Flask's own teardown code instead of the user's call site. Users who have defined `should_ignore_error` will see a warning pointing at Flask internals, not their code. All other `warnings.warn` calls in the file use `stacklevel=2`.

### 2. `BaseExceptionGroup` Conditional (Python Version Compatibility)
**File:** `src/flask/helpers.py:680`  
**Severity:** MODERATE  
**Detail:** `raise BaseExceptionGroup(message, self.errors)  # noqa: F821` — `BaseExceptionGroup` is only available Python 3.11+. The `noqa: F821` suppresses the "undefined name" linter error. If Flask's minimum Python version is raised past 3.10, this noqa can be removed. If it drops below 3.11, this will silently fail.

### 3. `should_ignore_error` Deprecated Stub Still Active
**File:** `src/flask/sansio/app.py:925`, `src/flask/app.py:999–1008`  
**Severity:** MODERATE  
**Detail:** The class attribute `should_ignore_error: None = None` was deprecated in Flask 3.2. It is referenced in `wsgi_app()` at line 1,609–1,614 of `app.py`. Until removed, every request cycle conditionally checks a `None` value that was designed to be removed.

### 4. Type-Unsound `make_response` Tuple Unpacking
**Files:** `src/flask/app.py:1290–1296`  
**Severity:** MODERATE  
**Detail:** Two `type: ignore[misc]` and `type: ignore[assignment,misc]` suppressions cover dynamic tuple-unpacking of the return value from view functions. This is a structural typing gap — mypy cannot verify correctness here, and a malformed view return (e.g., a 4-tuple) would fail at runtime.

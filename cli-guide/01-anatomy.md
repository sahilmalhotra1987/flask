# cli.py — Anatomy

## File at a Glance

| Metric | Value |
|---|---|
| Total lines | 1127 |
| Code lines | 781 |
| Language | Python 3.10+ |
| Complexity tier | COMPLEX (score 7/10) |
| Max indent depth | 6 |

---

## Structural Map (line ranges)

```
Lines 1-35      Imports & TYPE_CHECKING block
Lines 37-39     NoAppException — exception class
Lines 41-91     find_best_app() — module → Flask heuristic
Lines 94-117    _called_with_wrong_args() — private helper
Lines 120-197   find_app_by_string() — module + "name" → Flask
Lines 200-226   prepare_import() — file path → dotted module name
Lines 229-264   locate_app() — top-level entry for app resolution (3 overloads)
Lines 267-290   get_version() + version_option Click object
Lines 293-375   ScriptInfo class
Lines 375-402   pass_script_info decorator + with_appcontext()
Lines 405-437   AppGroup class
Lines 440-528   _set_app / _set_debug / _env_file_callback + their Click Options
Lines 531-688   FlaskGroup class
Lines 691-695   _path_is_ancestor() — private helper
Lines 698-763   load_dotenv() — reads .flaskenv / .env files
Lines 766-778   show_server_banner() — startup message helper
Lines 780-825   CertParamType — Click param type for --cert
Lines 828-864   _validate_key() — cross-validates --key vs --cert
Lines 867-879   SeparatedPathType — colon-separated paths for --extra-files
Lines 882-996   run_command — the `flask run` command
Lines 999-1045  shell_command — the `flask shell` command
Lines 1048-1108 routes_command — the `flask routes` command
Lines 1110-1119 cli — the global FlaskGroup instance (the flask command)
Lines 1122-1127 main() + __main__ guard
```

---

## Classes

### `NoAppException` (line 37)
```python
class NoAppException(click.UsageError):
```
- Inherits from `click.UsageError` so Click prints a clean error and exits with code 2
- Raised by `find_best_app`, `find_app_by_string`, `locate_app`, `ScriptInfo.load_app`

---

### `ScriptInfo` (line 293)
The central state object passed through the Click context tree.

| Attribute | Type | Purpose |
|---|---|---|
| `app_import_path` | `str \| None` | Set by `--app` or `FLASK_APP` env var |
| `create_app` | `Callable \| None` | Factory function supplied by `FlaskGroup` |
| `set_debug_flag` | `bool` | Whether to overwrite `app.debug` from env |
| `load_dotenv_defaults` | `bool` | Whether to load `.flaskenv`/`.env` on start |
| `data` | `dict` | Free-form storage for extensions |
| `_loaded_app` | `Flask \| None` | Cache: set after first `load_app()` call |

Key method:
```python
def load_app(self) -> Flask:
    # cached after first call
    # priority: create_app > app_import_path > auto-discover wsgi.py/app.py
```

---

### `AppGroup` (line 405)
```python
class AppGroup(click.Group):
```
- Used as `app.cli` and `blueprint.cli`
- Overrides `.command()` to wrap every callback with `with_appcontext` by default
- Overrides `.group()` to default sub-groups to `AppGroup` class

---

### `FlaskGroup` (line 531)
```python
class FlaskGroup(AppGroup):
```
The root `flask` command group. Adds:
- `_env_file_option`, `_app_option`, `_debug_option`, `version_option` params
- Auto-loads plugin commands from `flask.commands` entry_points
- Merges `app.cli` commands into itself via `get_command` / `list_commands`
- Creates a `ScriptInfo` in `make_context`

---

### `CertParamType` (line 780)
Accepts three forms for `--cert`:
1. Path to an existing `.pem` / `.crt` file (returns `str`)
2. The literal string `"adhoc"` (needs `cryptography` package)
3. A dotted import path to an `ssl.SSLContext` object

---

### `SeparatedPathType` (line 867)
Splits `--extra-files` and `--exclude-patterns` on the OS path separator (`:` / `;`) and validates each segment as a `click.Path`.

---

## Top-Level Functions

| Function | Signature | Returns | Purpose |
|---|---|---|---|
| `find_best_app` | `(module: ModuleType)` | `Flask` | Heuristic: checks `app`, `application`, then all Flask instances, then `create_app`/`make_app` factories |
| `find_app_by_string` | `(module, app_name: str)` | `Flask` | Parses `"name"` or `"name(args)"` via AST to call factory with literal args |
| `prepare_import` | `(path: str)` | `str` | Converts a file path to a dotted module name and mutates `sys.path` |
| `locate_app` | `(module_name, app_name, raise_if_not_found)` | `Flask \| None` | Imports module then delegates to `find_best_app` or `find_app_by_string` |
| `get_version` | `(ctx, param, value)` | `None` | Click eager callback that prints Python/Flask/Werkzeug versions |
| `load_dotenv` | `(path, load_defaults)` | `bool` | Merges `.flaskenv`, `.env`, and optional explicit path into `os.environ` |
| `show_server_banner` | `(debug, app_import_path)` | `None` | Prints startup lines once (skipped in reloader child processes) |
| `with_appcontext` | `(f: F)` | `F` | Decorator ensuring app context is active when `f` runs |
| `main` | `()` | `None` | Entry point — calls `cli.main()` |

---

## Module-Level Objects

| Name | Type | Purpose |
|---|---|---|
| `version_option` | `click.Option` | `--version` eager flag |
| `pass_script_info` | decorator | `@pass_script_info` injects `ScriptInfo` into command |
| `_app_option` | `click.Option` | `-A/--app` eager flag |
| `_debug_option` | `click.Option` | `--debug/--no-debug` flag |
| `_env_file_option` | `click.Option` | `-e/--env-file` eager flag |
| `run_command` | `click.Command` | The `flask run` command |
| `shell_command` | `click.Command` | The `flask shell` command |
| `routes_command` | `click.Command` | The `flask routes` command |
| `cli` | `FlaskGroup` | The global root `flask` CLI group |

---

**What to read next:** [02-core-architecture.md](02-core-architecture.md) — how the pieces connect at runtime

# cli.py — Reference Card

## Classes

| Class | Inherits | Line | Purpose |
|---|---|---|---|
| `NoAppException` | `click.UsageError` | 37 | Raised when Flask app cannot be found/loaded |
| `ScriptInfo` | `object` | 293 | Lazy app loader; Click context object |
| `AppGroup` | `click.Group` | 405 | Click group with auto app-context wrapping |
| `FlaskGroup` | `AppGroup` | 531 | Root `flask` CLI group; loads plugins + app commands |
| `CertParamType` | `click.ParamType` | 780 | Validates `--cert` as file/adhoc/SSLContext |
| `SeparatedPathType` | `click.Path` | 867 | Splits OS-separator-delimited paths for `--extra-files` |

---

## Public Functions

| Function | Signature | Returns | Line |
|---|---|---|---|
| `find_best_app` | `(module: ModuleType)` | `Flask` | 41 |
| `find_app_by_string` | `(module: ModuleType, app_name: str)` | `Flask` | 120 |
| `prepare_import` | `(path: str)` | `str` | 200 |
| `locate_app` | `(module_name: str, app_name: str \| None, raise_if_not_found: bool = True)` | `Flask \| None` | 241 |
| `get_version` | `(ctx: click.Context, param: click.Parameter, value: t.Any)` | `None` | 267 |
| `load_dotenv` | `(path: str \| PathLike \| None, load_defaults: bool = True)` | `bool` | 698 |
| `show_server_banner` | `(debug: bool, app_import_path: str \| None)` | `None` | 766 |
| `with_appcontext` | `(f: F)` | `F` | 380 |
| `main` | `()` | `None` | 1122 |

---

## Module-Level Objects

| Name | Type | Line | Purpose |
|---|---|---|---|
| `version_option` | `click.Option` | 283 | `--version` eager flag |
| `pass_script_info` | decorator | 375 | Injects `ScriptInfo` into command |
| `_app_option` | `click.Option` | 453 | `-A/--app` eager flag |
| `_debug_option` | `click.Option` | 485 | `--debug/--no-debug` flag |
| `_env_file_option` | `click.Option` | 517 | `-e/--env-file` eager flag |
| `run_command` | `click.Command` | 935 | `flask run` built-in command |
| `shell_command` | `click.Command` | 1001 | `flask shell` built-in command |
| `routes_command` | `click.Command` | 1061 | `flask routes` built-in command |
| `cli` | `FlaskGroup` | 1110 | Global root `flask` CLI group |

---

## `ScriptInfo` API

| Member | Type | Notes |
|---|---|---|
| `app_import_path` | `str \| None` | Set by `--app` / `FLASK_APP` |
| `create_app` | `Callable \| None` | Factory; bypasses path resolution |
| `set_debug_flag` | `bool` | Whether `app.debug` is set from env |
| `load_dotenv_defaults` | `bool` | Reads from `get_load_dotenv()` |
| `data` | `dict[Any, Any]` | Free-form storage for extensions |
| `load_app()` | `() -> Flask` | Cached; safe to call multiple times |

---

## `FlaskGroup.__init__` Parameters

| Parameter | Type | Default | Purpose |
|---|---|---|---|
| `add_default_commands` | `bool` | `True` | Register run/shell/routes |
| `create_app` | `Callable \| None` | `None` | App factory (skips discovery) |
| `add_version_option` | `bool` | `True` | Add `--version` |
| `load_dotenv` | `bool` | `True` | Load `.flaskenv`/`.env` on start |
| `set_debug_flag` | `bool` | `True` | Sync `app.debug` with env |

---

## App Discovery Priority

```
1. ScriptInfo.create_app (callable)
2. ScriptInfo.app_import_path ("module:name" or file path)
3. wsgi.py in cwd (auto-discover)
4. app.py in cwd (auto-discover)
5. NoAppException
```

---

## `find_best_app` Heuristics (in order)

```
1. module.app         if isinstance Flask
2. module.application if isinstance Flask
3. Only Flask instance in module.__dict__
4. module.create_app() called with no args
5. module.make_app()   called with no args
6. NoAppException
```

---

## `--cert` Option Values

| Value | Type | Requirements |
|---|---|---|
| `/path/to/cert.pem` | file path | `--key` also required |
| `adhoc` | string literal | `cryptography` package required |
| `mypackage.ctx` | dotted import | Must be `ssl.SSLContext` instance |

---

## `run_command` Options

| Option | Type | Default | Notes |
|---|---|---|---|
| `--host / -h` | `str` | `127.0.0.1` | Bind address |
| `--port / -p` | `int` | `5000` | Bind port |
| `--cert` | `CertParamType` | `None` | Enable HTTPS |
| `--key` | `click.Path` | `None` | Key for cert file |
| `--reload/--no-reload` | `bool` | `None` | Default: follows debug |
| `--debugger/--no-debugger` | `bool` | `None` | Default: follows debug |
| `--with-threads/--without-threads` | `bool` | `True` | Threaded mode |
| `--extra-files` | `SeparatedPathType` | `None` | Extra reload-watch paths |
| `--exclude-patterns` | `SeparatedPathType` | `None` | Fnmatch patterns to ignore |

---

## `routes_command` Sort Options

| `--sort` value | Sorts by |
|---|---|
| `endpoint` (default) | Endpoint name |
| `methods` | HTTP methods string |
| `domain` | Host or subdomain |
| `rule` | URL rule pattern |
| `match` | Flask routing match order |

---

## Environment Variables (FLASK_ prefix via Click auto_envvar_prefix)

| Env var | CLI equivalent | Used by |
|---|---|---|
| `FLASK_APP` | `--app` | `ScriptInfo.load_app()` |
| `FLASK_DEBUG` | `--debug` | `get_debug_flag()` in `app.py` |
| `FLASK_ENV_FILE` | `--env-file` | `_env_file_callback` |
| `FLASK_RUN_FROM_CLI` | (internal) | `Flask.run()` no-op guard |
| `FLASK_SKIP_DOTENV` | (internal) | `get_load_dotenv()` in helpers |

---

## Key Imports From This File (What Other Modules Use)

| Importer | What it imports |
|---|---|
| `flask/app.py` | `AppGroup` (for `self.cli`) |
| `flask/blueprints.py` | `AppGroup` (for `self.cli`) |
| `flask/testing.py` | `ScriptInfo` (for `FlaskCliRunner`) |
| `flask/__main__.py` | `main` |
| Third-party plugins | `FlaskGroup`, `AppGroup`, `with_appcontext` |

---

**What to read next:** [00-introduction.md](00-introduction.md) — start over with fresh eyes

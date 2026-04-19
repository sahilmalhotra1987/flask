# cli.py — Domain Specifics

## Flask-Specific Behaviors You Won't Find in Click Docs

---

## 1. The `FLASK_RUN_FROM_CLI` Guard

When `FlaskGroup.make_context()` runs, it sets:
```python
os.environ["FLASK_RUN_FROM_CLI"] = "true"
```

This is read by `Flask.run()` in `app.py`. When true, `Flask.run()` becomes a no-op. Without this, any app that calls `app.run()` at module level (not inside `if __name__ == "__main__"`) would start a second Werkzeug server when the CLI imports the module.

**Impact:** Any code path that bypasses `FlaskGroup.make_context()` (e.g., directly invoking `run_command` without going through `FlaskGroup`) will not set this flag.

---

## 2. `ScriptInfo` Is the Click Context Object

`FlaskGroup.make_context()` sets `obj=ScriptInfo(...)`. This means throughout the entire Click invocation tree:

```python
ctx.ensure_object(ScriptInfo)   # get or create ScriptInfo
ctx.obj                          # same thing (after make_context)
```

The `pass_script_info` decorator is sugar for `click.make_pass_decorator(ScriptInfo, ensure=True)`:

```python
@pass_script_info
def run_command(info: ScriptInfo, host: str, ...) -> None:
    app = info.load_app()
```

---

## 3. App Context via `ctx.with_resource()`

Flask uses Click's `ctx.with_resource()` to manage app context lifetime:

```python
ctx.with_resource(app.app_context())
```

This means:
- The app context is entered when the command context is created
- The app context is torn down when the Click context exits (including on error)
- No manual `with app.app_context():` block needed in command callbacks

---

## 4. The Eager Option Processing Order

Options marked `is_eager=True` are processed before non-eager options. The order in `params` list matters:

```
_env_file_option  (eager, first)  → load .flaskenv, .env
_app_option       (eager, second) → set app_import_path on ScriptInfo
_debug_option     (eager, third)  → set FLASK_DEBUG in os.environ
version_option    (eager, last)   → print version and exit
```

`_env_file_option` MUST come before `_app_option` because:
- `FLASK_APP` can be defined in `.env`
- The app import path must be known before calling `load_app()`

---

## 5. `no_args_is_help` Edge Case in `parse_args`

When `FlaskGroup` is configured with `no_args_is_help=True` (the default for Click groups), calling `flask` with no args would show help — but it would miss `FLASK_APP` if that was set via env var. `parse_args` handles this:

```python
def parse_args(self, ctx: click.Context, args: list[str]) -> list[str]:
    if (not args and self.no_args_is_help) or (
        len(args) == 1 and args[0] in self.get_help_option_names(ctx)
    ):
        _env_file_option.handle_parse_result(ctx, {}, [])
        _app_option.handle_parse_result(ctx, {}, [])
    return super().parse_args(ctx, args)
```

This manually triggers env var loading so `--help` shows commands from `app.cli`.

---

## 6. `locate_app` Import Error Distinction

There are two types of `ImportError`:
1. **Module does not exist** — `tb.tb_next` is `None` → `raise_if_not_found` controls behavior
2. **Module exists but has an error inside** — `tb.tb_next` is not `None` → always re-raised as `NoAppException`

```python
try:
    __import__(module_name)
except ImportError:
    if sys.exc_info()[2].tb_next:    # error was inside the module
        raise NoAppException(...)
    elif raise_if_not_found:
        raise NoAppException(...)
    else:
        return None
```

This means `locate_app("broken_module", None, raise_if_not_found=False)` still raises — only "not found" is suppressible.

---

## 7. Factory Function Argument Parsing via AST

`find_app_by_string` uses Python's `ast` module (not `eval`) to parse factory call expressions:

```python
expr = ast.parse(app_name.strip(), mode="eval").body
# "create_app"          → ast.Name
# "create_app()"        → ast.Call with no args
# 'create_app("foo")'   → ast.Call with ast.Constant arg
# "create_app(x+1)"     → ast.Call but literal_eval fails → NoAppException
```

Only literal values (`str`, `int`, `float`, `bool`, `None`, `list`, `dict`, `tuple`) are accepted as factory arguments. This is a security feature — arbitrary Python expressions are rejected.

---

## 8. `load_dotenv` Precedence and Encoding

```python
# Priority (later merges win, os.environ always wins):
data: dict[str, str | None] = {}
data |= dotenv.dotenv_values(".flaskenv", encoding="utf-8")   # lowest
data |= dotenv.dotenv_values(".env", encoding="utf-8")
data |= dotenv.dotenv_values(explicit_path, encoding="utf-8") # highest

for key, value in data.items():
    if key in os.environ or value is None:   # never overwrite env
        continue
    os.environ[key] = value
```

The UTF-8 encoding is explicit — dotenv's default is locale-dependent. HAM=火腿 in `.flaskenv` works because of this.

---

## 9. `CertParamType` — Three Certificate Modes

```
--cert /path/to/cert.pem         → (cert_path, key_path) via _validate_key
--cert adhoc                     → uses cryptography to generate self-signed cert
--cert mypackage.ssl_ctx_object  → import_string() → must be ssl.SSLContext instance
```

The `--key` option exposes itself as `expose_value=False` but modifies `ctx.params["cert"]` to become a tuple `(cert, key)`. This cross-parameter mutation happens in `_validate_key`.

---

## 10. Plugin Command Discovery

Flask uses the packaging entry_points API for plugins:

```python
for ep in importlib.metadata.entry_points(group="flask.commands"):
    self.add_command(ep.load(), ep.name)
```

Plugin packages advertise themselves in `pyproject.toml`:
```toml
[project.entry-points."flask.commands"]
db = "flask_migrate.cli:db"
```

This is loaded lazily (first `get_command` or `list_commands` call) and cached via `_loaded_plugin_commands = True`.

---

## 11. `shell_command` Context Initialization

The `flask shell` command does more than `python`:

```python
ctx: dict[str, t.Any] = {}

# 1. Executes PYTHONSTARTUP script if set
startup = os.environ.get("PYTHONSTARTUP")
if startup and os.path.isfile(startup):
    eval(compile(f.read(), startup, "exec"), ctx)

# 2. Populates with app's shell context
ctx.update(current_app.make_shell_context())   # adds app, g, db, etc.

# 3. Sets up readline tab completion pointing at the shell ctx dict
readline.set_completer(Completer(ctx).complete)

# 4. Calls sys.__interactivehook__ (enables history, etc.)
interactive_hook()

# 5. Drops into interactive console
code.interact(banner=banner, local=ctx)
```

`app.make_shell_context()` is where extensions add their objects (e.g., Flask-SQLAlchemy adds `db`).

---

**What to read next:** [11-reference-card.md](11-reference-card.md) — zero-prose lookup table

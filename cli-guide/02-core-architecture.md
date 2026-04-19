# cli.py — Core Architecture

## The Request Flow: From Shell to Running App

```
Terminal: flask --app myapp run --debug

  FlaskGroup.make_context()          [line 657]
    └─ Creates ScriptInfo(create_app=None, set_debug_flag=True)
    └─ Sets FLASK_RUN_FROM_CLI=true in os.environ

  Click option callbacks (eager, in order):
    1. _env_file_option  → load_dotenv()          [line 698]
       └─ reads .flaskenv then .env then --env-file
    2. _app_option       → _set_app()             [line 440]
       └─ stores "myapp" in ScriptInfo.app_import_path
    3. _debug_option     → _set_debug()           [line 468]
       └─ sets FLASK_DEBUG=1 in os.environ

  FlaskGroup.get_command("run")      [line 609]
    └─ loads plugin commands if not yet done
    └─ falls back to ScriptInfo.load_app() for app commands

  run_command callback               [line 935]
    └─ ScriptInfo.load_app()         [line 333]
       └─ prepare_import("myapp")    [line 200]
       └─ locate_app("myapp", None)  [line 241]
          └─ __import__("myapp")
          └─ find_best_app(module)   [line 41]
             └─ checks module.app / module.application
             └─ checks for single Flask instance
             └─ calls create_app() / make_app()
    └─ show_server_banner(debug, path)
    └─ werkzeug.run_simple(host, port, app, ...)
```

---

## App Discovery Priority Order

`ScriptInfo.load_app()` tries sources in this exact order:

```
1. self.create_app (callable passed to FlaskGroup/ScriptInfo constructor)
      ↓ if None
2. self.app_import_path (from --app flag or FLASK_APP env var)
      parse: "path:name" → prepare_import(path) + locate_app(module, name)
      ↓ if not set
3. Auto-discover by scanning cwd for:
      "wsgi.py"  → locate_app(import_name, None, raise_if_not_found=False)
      "app.py"   → locate_app(import_name, None, raise_if_not_found=False)
      ↓ if neither found
4. Raise NoAppException
```

---

## App Name Resolution in `find_best_app`

When no explicit name is given, `find_best_app` applies these heuristics in order:

```
Module attribute named "app"          → return it if isinstance Flask
Module attribute named "application"  → return it if isinstance Flask
Scan all module values                → return if exactly one Flask instance
                                        raise if multiple Flask instances
Attribute named "create_app"          → call with no args, return Flask
Attribute named "make_app"            → call with no args, return Flask
raise NoAppException
```

---

## App Context Lifecycle

Commands get an app context in two different ways:

```
Path A: Commands registered under app.cli or blueprint.cli
   FlaskGroup.get_command()
     └─ app.app_context() pushed via ctx.with_resource()     [line 632]
        └─ context is automatically cleaned up when Click ctx exits

Path B: Standalone commands decorated with @with_appcontext
   with_appcontext(f)
     └─ checks if current_app is already active              [line 396]
     └─ if not: ScriptInfo.load_app() + ctx.with_resource(app.app_context())
     └─ then invokes f

Path C: AppGroup.command() (default behavior)
   AppGroup.command()
     └─ automatically wraps f with with_appcontext           [line 423]
        (disable with with_appcontext=False)
```

---

## Plugin Command Loading

`FlaskGroup._load_plugin_commands()` is called lazily on first `get_command` or `list_commands`:

```python
for ep in importlib.metadata.entry_points(group="flask.commands"):
    self.add_command(ep.load(), ep.name)
```

Third-party packages expose CLI commands by adding to `pyproject.toml`:
```toml
[project.entry-points."flask.commands"]
mycommand = "mypackage.cli:mycommand"
```

---

## Environment Variable Integration

`FlaskGroup.__init__` sets `auto_envvar_prefix="FLASK"` on the Click context:

| CLI flag | Env var equivalent |
|---|---|
| `--app myapp` | `FLASK_APP=myapp` |
| `--debug` | `FLASK_DEBUG=1` |
| `--env-file .env.prod` | `FLASK_ENV_FILE=.env.prod` |

The `FLASK_` prefix is added automatically by Click for all options.

---

## dotenv Loading Order and Precedence

```
Lowest precedence:
  .flaskenv  (version-controlled defaults)
      ↓
  .env  (local overrides, git-ignored)
      ↓
  --env-file / FLASK_ENV_FILE  (explicit override)
      ↓
  os.environ (already-set values)  ← HIGHEST: never overwritten by dotenv
```

`load_dotenv` only sets a key if it is NOT already in `os.environ`.

---

## Class Inheritance Chain

```
click.BaseCommand
  └─ click.Command
  └─ click.MultiCommand
       └─ click.Group
            └─ AppGroup          (adds auto app-context wrapping)
                 └─ FlaskGroup   (adds app loading, plugin commands, options)
```

---

## What Breaks If This File Changes

| Subsystem | Dependency | Risk if broken |
|---|---|---|
| `flask/app.py` | `cli.AppGroup` assigned to `self.cli` | Every Flask app loses its `.cli` attribute |
| `flask/blueprints.py` | `cli.AppGroup` assigned to `self.cli` | All blueprint CLI commands stop working |
| `flask/testing.py` | `ScriptInfo` used in `FlaskCliRunner` | `app.test_cli_runner()` breaks |
| `flask/__main__.py` | `main()` | `python -m flask` fails |
| All plugin packages | `FlaskGroup`, `AppGroup`, `with_appcontext` | Entire plugin CLI ecosystem breaks |

---

**What to read next:** [04-hands-on-guide.md](04-hands-on-guide.md) — how to make changes safely

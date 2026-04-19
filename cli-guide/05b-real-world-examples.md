# cli.py — Real-World Examples (Actual Call Sites)

All examples below are taken from actual files in the repository.

---

## 1. `AppGroup` — Used as `app.cli` on Every Flask Instance

**File:** `flask/src/flask/app.py`, line 340

```python
self.cli = cli.AppGroup()
# ...
self.cli.name = self.name
```

Every `Flask()` instance gets an `AppGroup` as its `.cli` attribute. This is why users can write:

```python
app = Flask(__name__)

@app.cli.command()
def seed_db():
    click.echo("Seeding...")
```

---

## 2. `AppGroup` — Used as `blueprint.cli` on Every Blueprint

**File:** `flask/src/flask/blueprints.py`, line 49

```python
self.cli = AppGroup()
# ...
self.cli.name = self.name
```

Blueprint CLI commands are merged into `app.cli` during `register_blueprint()`.

**File:** `flask/src/flask/sansio/blueprints.py`, lines 337-347

```python
cli_resolved_group = options.get("cli_group", self.cli_group)

if self.cli.commands:
    if cli_resolved_group is None:
        app.cli.commands.update(self.cli.commands)   # merge flat
    else:
        self.cli.name = name
        app.cli.add_command(self.cli)                # nested under name
```

---

## 3. `ScriptInfo` — Used in `FlaskCliRunner`

**File:** `flask/src/flask/testing.py`, line 293

```python
cli = self.app.cli

if mix_stderr is not None:
    kwargs["mix_stderr"] = mix_stderr

return cli.main(
    args=args or (),
    prog_name=self.app.name or "flask",
    obj=ScriptInfo(create_app=lambda: self.app),
    standalone_mode=False,
    **kwargs,
)
```

`test_cli_runner()` constructs a `ScriptInfo` with a `create_app` lambda that always returns the test app, bypassing all discovery logic.

---

## 4. `main()` — The `python -m flask` Entry Point

**File:** `flask/src/flask/__main__.py`, line 1

```python
from .cli import main

main()
```

This two-line file is why `python -m flask run` works — Python executes `__main__.py` which calls `main()` which calls `cli.main()` on the global `FlaskGroup` instance.

---

## 5. `FlaskGroup` — Advanced Custom Script

**File:** `flask/docs/cli.rst`, line 485 (documentation showing real pattern)

```python
from flask.cli import FlaskGroup

def create_app():
    app = Flask(__name__)
    # ...
    return app

@click.group(cls=FlaskGroup, create_app=create_app)
def cli(**params):
    pass

if __name__ == "__main__":
    cli()
```

Used when a project needs a custom CLI entry point (e.g., `manage.py`) instead of the `flask` command.

---

## 6. `AppGroup` — Blueprint CLI in Docs

**File:** `flask/docs/cli.rst`, line 346

```python
from flask.cli import AppGroup

user_cli = AppGroup("user")

@user_cli.command("create")
def create_user():
    ...

app.cli.add_command(user_cli)
```

---

## 7. `with_appcontext` — Standalone Command Decorator

**File:** `flask/docs/cli.rst`, line 434

```python
from flask.cli import with_appcontext

@click.command()
@with_appcontext
def sync():
    click.echo(current_app.name)
```

Used on Click commands that are NOT registered under `app.cli` and therefore don't get an app context automatically.

---

## 8. Test: `ScriptInfo` with Explicit Import Path

**File:** `flask/tests/test_cli.py`, lines 248-263

```python
obj = ScriptInfo(app_import_path="cliapp.app:testapp")
app = obj.load_app()
assert app.name == "testapp"
assert obj.load_app() is app   # cached

# also works with absolute file paths
cli_app_path = str(test_path / "cliapp" / "app.py")
obj = ScriptInfo(app_import_path=cli_app_path)
app = obj.load_app()
assert app.name == "testapp"
```

---

## 9. Test: `FlaskGroup` with `create_app` Lambda

**File:** `flask/tests/test_cli.py`, lines 302-304

```python
cli = FlaskGroup(create_app=lambda: app)
result = runner.invoke(cli, ["check", "x"], standalone_mode=False)
assert result.return_value == (True, True)
```

The `create_app=lambda: app` pattern is the standard test idiom for `FlaskGroup`.

---

## 10. Test: Plugin Blueprint Commands

**File:** `flask/tests/test_cli.py`, lines 649-689

```python
custom = Blueprint("custom", __name__, cli_group="customized")

@custom.cli.command("custom")
def custom_command():
    click.echo("custom_result")

app.register_blueprint(custom)
app_runner = app.test_cli_runner()
result = app_runner.invoke(args=["customized", "custom"])
assert "custom_result" in result.output
```

Shows the full chain: blueprint `.cli` → `register_blueprint` → `FlaskGroup.get_command` → command dispatch.

---

**What to read next:** [09-domain-specifics.md](09-domain-specifics.md) — Flask-specific CLI behaviors and edge cases

# cli.py — Hands-On Guide

## Before Touching cli.py

1. Check `tech-debt-report/01-hotspots.md` — `cli.py` is listed as a high-churn file
2. Run `/developer-workflow file-explainer` first (not just Read)
3. Map all callers: `app.py`, `blueprints.py`, `testing.py`, `__main__.py`
4. The 4 overlapping app-loading functions (`find_best_app`, `find_app_by_string`, `locate_app`, `ScriptInfo.load_app`) are the danger zone — understand all before changing any

---

## Pattern 1: Adding a New Built-In Command

The pattern used by `run_command`, `shell_command`, `routes_command`:

```python
# Step 1: Define with @click.command and @with_appcontext or @pass_script_info
@click.command("mycommand", short_help="One-line description.")
@click.option("--flag", is_flag=True, help="Enable something.")
@with_appcontext
def my_command(flag: bool) -> None:
    """Longer description shown in --help."""
    # current_app is available here because of @with_appcontext
    click.echo(current_app.name)

# Step 2: Register it on the global FlaskGroup
#   In FlaskGroup.__init__ (line 593-596) add:
if add_default_commands:
    self.add_command(run_command)
    self.add_command(shell_command)
    self.add_command(routes_command)
    self.add_command(my_command)   # <- add here
```

Do NOT call `my_command.params.insert(0, _debug_option)` unless you specifically need `--debug` on the subcommand (only `run_command` does this).

---

## Pattern 2: Adding a New Click Parameter Type

Follow `CertParamType` (line 780) or `SeparatedPathType` (line 867):

```python
class MyParamType(click.ParamType):
    name = "mytype"

    def convert(
        self,
        value: t.Any,
        param: click.Parameter | None,
        ctx: click.Context | None,
    ) -> t.Any:
        # validate / transform value
        # on error: self.fail("message", param, ctx)
        return transformed_value
```

Rules:
- Always accept `t.Any` as `value` — Click may pass already-converted objects on shell completion
- Call `self.fail()` not `raise click.BadParameter(...)` directly
- Import optional dependencies inside `convert()`, not at module level

---

## Pattern 3: Adding a New Global Option to `FlaskGroup`

Follow `_app_option`, `_debug_option`, `_env_file_option`:

```python
def _set_my_option(
    ctx: click.Context, param: click.Option, value: str | None
) -> str | None:
    # do something with value
    info = ctx.ensure_object(ScriptInfo)
    info.data["my_key"] = value
    return value

_my_option = click.Option(
    ["--my-option"],
    help="...",
    is_eager=True,          # process before non-eager options
    expose_value=False,     # don't pass to group callback
    callback=_set_my_option,
)
```

Then in `FlaskGroup.__init__`:
```python
params.extend((_env_file_option, _app_option, _debug_option, _my_option))
```

**Order matters:** `_env_file_option` MUST come first (env vars loaded before app loaded).

---

## Pattern 4: Testing a CLI Command

Always use `CliRunner` from `click.testing` — never call the command function directly:

```python
from click.testing import CliRunner
from flask.cli import FlaskGroup

def test_my_command():
    def create_app():
        app = Flask("testapp")
        return app

    cli = FlaskGroup(create_app=create_app)
    runner = CliRunner()
    result = runner.invoke(cli, ["mycommand", "--flag"])
    assert result.exit_code == 0
    assert "testapp" in result.output
```

For commands that need a `ScriptInfo` directly:
```python
obj = ScriptInfo(create_app=lambda: Flask("testapp"))
result = runner.invoke(my_command, obj=obj)
```

For testing `run_command` option validation (no server started):
```python
ctx = run_command.make_context("run", ["--cert", __file__, "--key", __file__])
assert ctx.params["cert"] == (__file__, __file__)
```

---

## Common Pitfalls

### Pitfall 1: `FLASK_RUN_FROM_CLI` guard
`FlaskGroup.make_context()` sets `os.environ["FLASK_RUN_FROM_CLI"] = "true"`. This is what prevents `app.run()` calls inside `if __name__ == "__main__"` guards from starting a second server. If you bypass `make_context`, this flag won't be set.

### Pitfall 2: `locate_app` import error distinction
```python
# Only re-raises ImportError if it happened INSIDE the module (tb.tb_next is not None)
# If the module itself doesn't exist, behavior depends on raise_if_not_found:
locate_app("notexist", None)                     # raises NoAppException
locate_app("notexist", None, raise_if_not_found=False)  # returns None
locate_app("cliapp.importerrorapp", None, raise_if_not_found=False)  # still raises
```

### Pitfall 3: `_called_with_wrong_args` traceback inspection
`find_best_app` and `find_app_by_string` call factories with no args and check if a `TypeError` came from the call site or from inside the factory. The check uses `tb.tb_frame.f_code is f.__code__`. This means `del tb` in the `finally` block is required to break a circular reference — do not remove it.

### Pitfall 4: `ScriptInfo.data` is not thread-safe
`ScriptInfo.data` is a plain dict. Do not write to it from parallel threads.

### Pitfall 5: `--debug` on `run_command` is injected manually
```python
run_command.params.insert(0, _debug_option)   # line 996
```
The `--debug` option is added to `run_command` after the function is defined (not via decorator). This is because the option must appear before other params in the help text and before Click processes it eagerly.

---

## Running the Test Suite

```bash
# Full suite (required — do not run only test_cli.py)
python -m pytest

# CLI tests only (for iteration, then run full suite before commit)
python -m pytest flask/tests/test_cli.py -v

# Specific test
python -m pytest flask/tests/test_cli.py::test_scriptinfo -v
```

---

**What to read next:** [05b-real-world-examples.md](05b-real-world-examples.md) — actual call sites in the codebase

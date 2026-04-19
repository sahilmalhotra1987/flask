# cli.py — Introduction

## What This File Does

`flask/src/flask/cli.py` is the **single file responsible for the entire `flask` command-line interface**. It does exactly one thing: bridge the gap between a terminal invocation (`flask run`, `flask shell`, `flask routes`) and a running Flask application object.

Every time a developer types `flask <command>`, this file:
1. Discovers and loads the Flask application from the environment
2. Pushes an application context so commands can use `current_app`
3. Dispatches to the appropriate built-in or user-defined command

---

## The One-Line Summary

> `cli.py` loads a Flask app from a module path, environment variable, or factory function, then dispatches CLI commands with an active app context.

---

## Who Uses This File

| Consumer | What they import | Why |
|---|---|---|
| `flask/__main__.py` | `main` | `python -m flask` entry point |
| `flask/app.py` | `AppGroup` | `self.cli = cli.AppGroup()` on every Flask instance |
| `flask/blueprints.py` | `AppGroup` | `self.cli = AppGroup()` on every Blueprint |
| `flask/testing.py` | `ScriptInfo` | `FlaskCliRunner` uses it to build the CLI context |
| Third-party plugins | `FlaskGroup`, `with_appcontext` | Custom CLI entry points and commands |

---

## Entry Points

Two ways this file is invoked:

```
# 1. Shell command (pyproject.toml scripts entry)
flask run

# 2. Module run
python -m flask run
```

Both paths end at `main()` → `cli.main()` where `cli` is the global `FlaskGroup` instance at line 1110.

---

## Key Concepts at a Glance

| Concept | Short definition |
|---|---|
| `ScriptInfo` | Lazy container that resolves and caches the Flask app |
| `FlaskGroup` | The root Click group — the `flask` command itself |
| `AppGroup` | Click group that auto-wraps commands with app context |
| `with_appcontext` | Decorator that ensures an app context exists when a command runs |
| `locate_app` | Resolves a dotted module path + optional name to a Flask instance |
| `NoAppException` | Raised when no Flask app can be found or loaded |

---

**What to read next:** [01-anatomy.md](01-anatomy.md) — detailed map of every class and function

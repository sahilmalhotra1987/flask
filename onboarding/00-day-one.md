# Day One: Setup Checklist

Get the app running locally in under 30 minutes.

---

## Prerequisites

Install these before touching the repo:

| Tool | Version | Check command |
|------|---------|---------------|
| Python | >= 3.10 | `python --version` |
| uv | latest | `uv --version` |
| Git | any | `git --version` |

Install `uv` if missing:

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

---

## Clone and Install

```bash
# Clone the repo (replace URL with your fork if contributing)
git clone https://github.com/pallets/flask.git
cd flask

# Install all dependencies (dev, tests, typing, pre-commit) from the lock file
uv sync --locked
```

`uv sync` reads `uv.lock` and installs an exact, reproducible environment into `.venv/`. You do not need to activate the virtualenv manually — `uv run` handles it.

---

## Environment Setup

Flask itself requires no `.env` file for development. The test suite clears these env vars automatically via `conftest.py`:

- `FLASK_APP`
- `FLASK_DEBUG`
- `FLASK_ENV_FILE`

If you are running the tutorial example app, set:

```bash
export FLASK_APP=flaskr
export FLASK_DEBUG=1   # enables auto-reload
```

---

## Run the App Locally

Flask is a library, not a runnable server by itself. Use one of the bundled example apps:

```bash
cd flask/examples/tutorial

# Install the example in editable mode
uv pip install -e .

# Initialize the database (tutorial app uses SQLite)
flask --app flaskr init-db

# Start the dev server
flask --app flaskr run --debug
```

Open http://127.0.0.1:5000 in your browser. You should see the Flaskr blog homepage.

---

## Verify the Installation

```bash
# From the flask/ directory — confirm the package imports cleanly
uv run python -c "import flask; print(flask.__version__)"
```

Expected output: `3.2.0.dev` (or similar dev version).

---

## Run the Tests

```bash
# From the flask/ directory
uv run pytest

# Run with verbose output and short tracebacks
uv run pytest -v --tb=short

# Run a single test file
uv run pytest tests/test_basic.py -v

# Run with coverage report
uv run pytest --cov --cov-report=term-missing
```

All tests should pass on a clean checkout. If any fail, check your Python version (`python --version`) — the suite requires Python 3.10+.

---

## Set Up Pre-commit Hooks (optional but recommended)

```bash
uv run pre-commit install
```

After this, every `git commit` will automatically run ruff (lint + format), codespell, and whitespace fixers. If a hook fails, fix the reported issues and re-stage.

---

## Day-One Verification Checklist

- [ ] `uv sync --locked` completes without errors
- [ ] `uv run python -c "import flask; print(flask.__version__)"` prints a version
- [ ] `uv run pytest` passes all tests
- [ ] Tutorial app starts and loads in browser
- [ ] `uv run pre-commit install` succeeds (optional)

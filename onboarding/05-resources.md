# Resources Reference

---

## Key Files to Know

| Path | What it is | When to read it |
|------|-----------|-----------------|
| `flask/src/flask/app.py` | The `Flask` class — request dispatch, route registration, error handling | First file to read; everything flows through here |
| `flask/src/flask/ctx.py` | `RequestContext` and `AppContext` — how context-locals are pushed/popped | When you hit any "outside of context" error |
| `flask/src/flask/globals.py` | Proxy objects: `request`, `g`, `session`, `current_app` | When you want to understand how thread-safe globals work |
| `flask/src/flask/sansio/app.py` | IO-free base class — route registration, Blueprint loading, config | When modifying routing or Blueprint behavior |
| `flask/src/flask/blueprints.py` | Blueprint implementation | When adding or debugging Blueprint-registered routes |
| `flask/src/flask/cli.py` | `flask run`, `flask shell`, custom CLI commands | When adding CLI commands or debugging startup |
| `flask/src/flask/sessions.py` | Signed-cookie session implementation | When touching session behavior or cookies |
| `flask/src/flask/testing.py` | `FlaskClient` and test utilities | When writing tests; understand what `client.get()` does |
| `flask/tests/conftest.py` | Pytest fixtures: `app`, `client`, `app_ctx`, `req_ctx` | Before writing any test — these are your building blocks |
| `flask/pyproject.toml` | Dependencies, dev tools config (ruff, mypy, pyright, tox, pytest) | When adding deps, changing linter rules, or debugging CI config |
| `flask/.pre-commit-config.yaml` | Pre-commit hooks: ruff, codespell, whitespace fixers | When a commit is blocked by a hook |
| `flask/.github/workflows/tests.yaml` | CI pipeline — Python matrix, typing check | Before opening a PR; see exactly what CI will run |
| `flask/CHANGES.rst` | Changelog — every user-visible change | Before opening a PR; add your entry here |
| `flask/docs/contributing.rst` | Upstream contributing guide (links to palletsprojects.com) | First day reading |
| `flask/guide/` | Deep-dive guide series on Flask internals (generated) | When studying internals: start with `02-core-architecture.md` |
| `CONTRIBUTION-WORKFLOW.md` | Multi-phase skill workflow for zero-breakage contributions | Before touching any code in this repo |
| `ZERO-BREAKAGE-MANUAL.md` | Hands-on pre-commit / pre-PR checklist | Run through this before every PR |

---

## Key Commands Cheatsheet

```bash
# --- Setup ---
uv sync --locked                         # install all deps from lock file
uv run pre-commit install                 # install git hooks

# --- Running ---
flask --app flaskr run --debug           # start tutorial example app
uv run python -c "import flask; print(flask.__version__)"  # verify install

# --- Testing ---
uv run pytest                            # run full test suite
uv run pytest tests/test_basic.py -v     # run one test file
uv run pytest -x --tb=long              # stop on first failure, full traceback
uv run pytest --cov --cov-report=term-missing  # with coverage
uv run pytest -k "test_session"          # run tests matching a name pattern

# --- Linting & Formatting ---
uv run ruff check src/ tests/           # lint (reports issues)
uv run ruff format src/ tests/          # format (auto-fixes)
uv run pre-commit run --all-files       # run all hooks on everything

# --- Type Checking ---
uv run mypy                              # mypy strict mode
uv run pyright                           # pyright basic mode

# --- Full CI equivalent (via tox) ---
uv run --no-default-groups --group dev tox run   # run all tox envs

# --- Dependency Management ---
uv add <package>                         # add a runtime dep
uv add --group tests <package>           # add a test dep
uv lock -U                               # update all deps in lock file
uv sync --locked                         # sync from lock file

# --- Git ---
git checkout -b fix/<description>        # create a feature branch
git log --oneline -20                    # recent commits
git diff --staged | grep -i -E "(password|secret|token|key)" || echo "Clean"
                                         # pre-commit secrets check
```

---

## Where to Find Help

| Resource | URL / Location | Use for |
|----------|---------------|---------|
| Official Flask docs | https://flask.palletsprojects.com/ | API reference, tutorials |
| Pallets Discord | https://discord.gg/pallets | Questions, maintainer chat (#flask channel) |
| GitHub Issues | https://github.com/pallets/flask/issues | Bug reports, feature requests |
| GitHub Discussions | https://github.com/pallets/flask/discussions | Usage questions |
| Pallets contributing guide | https://palletsprojects.com/contributing/ | PR standards, code of conduct |
| Werkzeug docs | https://werkzeug.palletsprojects.com/ | Routing, request/response internals |
| Jinja2 docs | https://jinja.palletsprojects.com/ | Template syntax and extensions |
| `guide/` directory | `flask/guide/*.md` | Deep-dive on Flask internals |

---

## Who Owns What (by commit volume)

From `git log` history:

| Contributor | Commits | Primary areas |
|-------------|---------|---------------|
| David Lord | 1833 | Everything — primary maintainer, all active development |
| Armin Ronacher | 1191 | Original creator — core architecture (mostly historical) |
| Markus Unterwaditzer | 274 | Testing utilities, sessions |
| Ron DuPlain | 122 | CLI, server runner |
| Kenneth Reitz | 116 | Initial project tooling, packaging |
| Grey Li | 105 | Docs, examples |
| pgjones | 49 | Async support, Quart compatibility |

**For code review and maintainer questions:** tag `@davidism` (David Lord) on GitHub issues and PRs. He is the active maintainer. For urgent matters, use the `#pallets` channel on Discord.

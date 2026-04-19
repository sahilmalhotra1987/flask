# Complexity Report

Data only. All measurements are from static analysis of `flask/src/flask/` Python source files.

---

## Largest Files

| Rank | File | Total Lines | Code Lines | `type: ignore` |
|---|---|---|---|---|
| 1 | `generate_guide.py` | 2,940 | 1,994 | 0 |
| 2 | `src/flask/app.py` | 1,625 | 1,235 | 19 |
| 3 | `src/flask/cli.py` | 1,127 | 825 | 7 |
| 4 | `src/flask/sansio/app.py` | 1,010 | 676 | 5 |
| 5 | `src/flask/sansio/scaffold.py` | 792 | 534 | 1 |
| 6 | `src/flask/sansio/blueprints.py` | 692 | 557 | 3 |
| 7 | `src/flask/helpers.py` | 682 | 513 | 7 |
| 8 | `src/flask/ctx.py` | 540 | 394 | 4 |
| 9 | `src/flask/sessions.py` | 385 | 279 | 10 |
| 10 | `src/flask/config.py` | 367 | 282 | 0 |
| 11 | `src/flask/json/tag.py` | 327 | 227 | 0 |
| 12 | `src/flask/testing.py` | 298 | 231 | 3 |
| 13 | `src/flask/wrappers.py` | 257 | 175 | 0 |
| 14 | `src/flask/json/provider.py` | 215 | 157 | 0 |
| 15 | `src/flask/templating.py` | 212 | 164 | 0 |

---

## Longest Functions

| Rank | File | Line | Function | Lines | Args | Nesting |
|---|---|---|---|---|---|---|
| 1 | `generate_guide.py` | 10 | `create_guide_files` | 2,925 | 1 | N/A |
| 2 | `src/flask/app.py` | 1,224 | `make_response` | 141 | 2 | 6 |
| 3 | `src/flask/sansio/scaffold.py` | 75 | `Scaffold.__init__` | 141 | 6 | 1 |
| 4 | `src/flask/sansio/app.py` | 279 | `App.__init__` | 130 | 11 | 2 |
| 5 | `src/flask/helpers.py` | 417 | `send_file` | 124 | 8 | 0 |
| 6 | `src/flask/app.py` | 632 | `run` | 122 | 5 | 2 |
| 7 | `src/flask/app.py` | 1,102 | `Flask.url_for` | 121 | 6 | 3 |
| 8 | `src/flask/sansio/blueprints.py` | 273 | `register` | 105 | 3 | 4 |
| 9 | `src/flask/helpers.py` | 63 | `stream_with_context` | 86 | 1 | 3 |
| 10 | `src/flask/cli.py` | 120 | `find_app_by_string` | 78 | 2 | 4 |
| 11 | `src/flask/cli.py` | 698 | `load_dotenv` | 66 | 2 | 3 |
| 12 | `src/flask/sansio/scaffold.py` | 368 | `add_url_rule` | 66 | 5 | 0 |
| 13 | `src/flask/config.py` | 126 | `from_prefixed_env` | 60 | 3 | 3 |
| 14 | `src/flask/cli.py` | 935 | `run_command` | 59 | 9 | 3 |
| 15 | `src/flask/ctx.py` | 446 | `AppContext.pop` | 59 | 2 | 2 |

---

## Deepest Nesting

| Rank | File | Line | Function | Nesting Depth | Lines |
|---|---|---|---|---|---|
| 1 | `src/flask/app.py` | 1,224 | `make_response` | 6 | 141 |
| 2 | `src/flask/cli.py` | 41 | `find_best_app` | 5 | 51 |
| 3 | `src/flask/cli.py` | 791 | `CertParamType.convert` | 5 | 35 |
| 4 | `src/flask/app.py` | 1,366 | `preprocess_request` | 4 | 27 |
| 5 | `src/flask/app.py` | 1,420 | `do_teardown_request` | 4 | 32 |
| 6 | `src/flask/cli.py` | 120 | `find_app_by_string` | 4 | 78 |
| 7 | `src/flask/cli.py` | 241 | `locate_app` | 4 | 24 |
| 8 | `src/flask/cli.py` | 333 | `load_app` | 4 | 40 |
| 9 | `src/flask/sansio/app.py` | 865 | `_find_error_handler` | 4 | 24 |
| 10 | `src/flask/sansio/blueprints.py` | 273 | `register` | 4 | 105 |

---

## Files With Most Parameters Per Function

| Rank | File | Line | Function | Params | Lines | Nesting |
|---|---|---|---|---|---|---|
| 1 | `src/flask/sansio/app.py` | 279 | `App.__init__` | 11 | 130 | 2 |
| 2 | `src/flask/app.py` | 310 | `Flask.__init__` | 11 | 54 | 1 |
| 3 | `src/flask/sansio/blueprints.py` | 174 | `Blueprint.__init__` | 11 | 38 | 1 |
| 4 | `src/flask/blueprints.py` | 19 | `Blueprint.__init__` (concrete) | 11 | 35 | 0 |
| 5 | `src/flask/cli.py` | 935 | `run_command` | 9 | 59 | 3 |
| 6 | `src/flask/helpers.py` | 417 | `send_file` | 8 | 124 | 0 |
| 7 | `src/flask/sansio/scaffold.py` | 75 | `Scaffold.__init__` | 6 | 141 | 1 |
| 8 | `src/flask/app.py` | 1,102 | `Flask.url_for` | 6 | 121 | 3 |
| 9 | `src/flask/testing.py` | 49 | `EnvironBuilder.__init__` | 6 | 38 | 2 |
| 10 | `src/flask/cli.py` | 563 | `FlaskGroup.__init__` | 6 | 36 | 1 |

---

## God Classes (> 20 Methods)

| File | Line | Class | Methods | Bases | Notes |
|---|---|---|---|---|---|
| `src/flask/sansio/app.py` | 59 | `App` | 38 | 1 | Owns routing, config, error handling, templates, debug — 5 responsibilities |
| `src/flask/sansio/blueprints.py` | 119 | `Blueprint` (base) | 38 | 1 | Same breadth as App |
| `src/flask/app.py` | 109 | `Flask` | 35 | 1 | Adds WSGI dispatch and response shaping to `App` |
| `src/flask/sansio/scaffold.py` | 52 | `Scaffold` | 30 | 0 | Foundation class; owns all decorator/template/static logic |

---

## Circular Dependencies

No circular imports detected. The import graph flows cleanly:

```
__init__.py
  -> app.py -> sansio/app.py -> sansio/scaffold.py
  -> blueprints.py -> sansio/blueprints.py -> sansio/scaffold.py
  -> helpers.py -> globals.py
  -> ctx.py -> globals.py
  -> sessions.py -> json/tag.py
  -> cli.py (standalone)
  -> typing.py (TYPE_CHECKING only)
```

`sessions.py` uses `if TYPE_CHECKING` to import `Flask` and `Request`, avoiding a circular dependency. `cli.py` imports `Flask` locally inside `find_best_app()` for the same reason.

---

## Git Churn (Last 100 Commits)

| File | Commits | Risk |
|---|---|---|
| `src/flask/sansio/app.py` | 8 | Highest churn; active sansio migration work |
| `src/flask/app.py` | 7 | Core Flask class changes |
| `src/flask/helpers.py` | 6 | Helper function updates |
| `src/flask/ctx.py` | 6 | Context lifecycle fixes (teardown ordering) |
| `src/flask/templating.py` | 4 | Template loading |
| `tests/test_reqctx.py` | 4 | Tests tracking ctx.py changes |
| `tests/test_basic.py` | 4 | Broad integration tests |

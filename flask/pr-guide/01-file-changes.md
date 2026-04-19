# File-by-File Change Analysis

---

## 1. `src/flask/cli.py` — Core Feature Change

**Tech-debt rank: #4 (high-churn, nesting depth 5, 4 overlapping app-loading functions)**

### What changed

- Added `import json` to the stdlib imports (correctly placed in alphabetical order).
- Added `@click.option("--json", "output_json", ...)` decorator to `routes_command`.
  - The parameter name is aliased to `output_json` to avoid shadowing Python's built-in `json` name — correct practice.
- Added `output_json: bool` parameter to `routes_command` signature.
- Refactored shared setup (`ignored_methods`, `host_matching`, `has_domain`) to execute before the JSON/text branch split. Previously, the text path computed these inline; moving them up eliminates duplication.
- JSON path: iterates `rules`, builds a list of dicts with keys `endpoint`, `methods` (sorted list), `rule`, and conditionally `host` or `subdomain`. Sorts using a `sort_key_map` dict (supports `endpoint`, `methods`, `domain`, `rule`; `match` order is not supported in JSON mode — see Risk Analysis). Emits via `click.echo(json.dumps(data, indent=2))`.
- Text path: unchanged in logic; early return added after JSON output.
- Docstring updated to reStructuredText with `.. versionchanged:: 3.2`.

### Diff summary

```
+ import json                          # stdlib, correctly ordered
+ @click.option("--json", ...)         # additive CLI option
  def routes_command(sort, all_methods, output_json):
+     ignored_methods = ...            # moved up, shared by both paths
+     host_matching = ...              # moved up
+     has_domain = ...                 # moved up
+     if output_json:
+         # build data list, sort, echo JSON
+         return
      if not rules:                    # existing text path unchanged
```

---

## 2. `src/flask/helpers.py` — New `no_content()` Helper

### What changed

- Added `no_content() -> Response` function after `make_response`.
- Returns `current_app.response_class(status=204)` — respects app-level `response_class` override.
- Docstring includes a code example, `.. versionadded:: 3.2`, and a description of the intended use case.

### Design notes

- Uses `current_app.response_class` rather than `Response` directly — consistent with how `make_response` works and allows subclasses to override the response class.
- No parameters — intentionally minimal; a 204 response has no body by spec.

---

## 3. `src/flask/__init__.py` — Public API Export

### What changed

```python
+ from .helpers import no_content as no_content
```

Added in alphabetical order among other helper imports. The `as no_content` form is required by the Flask codebase's re-export convention (makes the symbol visible to static type checkers via `py.typed`).

---

## 4. `tests/test_cli.py` — 6 New Tests in `TestRoutes`

| Test | What it verifies |
|------|-----------------|
| `test_json_output` | Exit code 0, valid JSON list, required keys present, `methods` is a list |
| `test_json_no_routes` | Empty app emits `[]` (not the text "No routes were registered.") |
| `test_json_excludes_head_options_by_default` | HEAD and OPTIONS absent when `--all-methods` not given |
| `test_json_all_methods` | HEAD and OPTIONS present when `--all-methods` given alongside `--json` |
| `test_json_with_subdomain` | `subdomain` key present when a subdomain rule exists |
| `test_json_with_host_matching` | `host` key present when `host_matching=True` |

---

## 5. `tests/test_helpers.py` — 3 New Tests in `TestNoContent`

| Test | What it verifies |
|------|-----------------|
| `test_status_code` | Response status is 204 |
| `test_empty_body` | `response.data == b""` |
| `test_uses_app_response_class` | Return type is `flask.Response` (respects response_class) |

---

## 6. `CHANGES.rst` — Changelog

Single bullet entry added at the top of the `Version 3.2.0 / Unreleased` block. Follows existing style (no PR/issue reference since this is pre-merge).

# Test Coverage Analysis

## Summary

9 new tests added across 2 test files. All critical happy paths are covered. Two gaps identified.

---

## New Tests: `tests/test_cli.py` — `TestRoutes` class

### `test_json_output`
- **Covers:** Basic `--json` flag, exit code, JSON parsability, required top-level keys (`endpoint`, `methods`, `rule`), `methods` is a list.
- **Fixture used:** `invoke` (shared app with `yyy_get_post` and `aaa_post` routes).
- **Verdict:** Good foundational test.

### `test_json_no_routes`
- **Covers:** Empty app with no rules — output must be `[]` (not the text-mode message "No routes were registered.").
- **Important:** The JSON path does not have a special "no routes" branch; it naturally produces `[]`. This test pins that behaviour.
- **Verdict:** Correct edge-case coverage.

### `test_json_excludes_head_options_by_default`
- **Covers:** Default behaviour — HEAD and OPTIONS filtered from `methods` list without `--all-methods`.
- **Verdict:** Mirrors the existing text-mode `test_all_methods` for JSON output.

### `test_json_all_methods`
- **Covers:** `--json --all-methods` combination — HEAD and OPTIONS present in the `methods` list.
- **Verdict:** Correct flag interaction test.

### `test_json_with_subdomain`
- **Covers:** Subdomain-aware apps — `subdomain` key present in output when `SERVER_NAME` / subdomain routing is active.
- **Verdict:** Matches the existing text-mode `test_subdomain`.

### `test_json_with_host_matching`
- **Covers:** Host-matching apps — `host` key present in output when `url_map.host_matching=True`.
- **Verdict:** Matches the existing text-mode `test_host`.

---

## New Tests: `tests/test_helpers.py` — `TestNoContent` class

### `test_status_code`
- **Covers:** HTTP 204 status code returned.

### `test_empty_body`
- **Covers:** `response.data == b""` — no body content.

### `test_uses_app_response_class`
- **Covers:** Return type is `flask.Response`, confirming `current_app.response_class` is used and not a bare `werkzeug.wrappers.Response`.

---

## Coverage Gaps

### Gap 1 — `--sort` with `--json` (MEDIUM priority)

No test exercises `--sort` combined with `--json`. The sort logic in JSON mode uses a `sort_key_map` that includes `endpoint`, `methods`, `domain`, and `rule` but silently skips `match`. The following scenarios are untested:

- `flask routes --json --sort endpoint` — is output in endpoint order?
- `flask routes --json --sort methods` — is output in methods order?
- `flask routes --json --sort match` — is the silent no-op acceptable? Should it warn?

**Recommended test to add:**
```python
def test_json_sort_endpoint(self, invoke):
    result = invoke(["routes", "--json", "--sort", "endpoint"])
    data = json.loads(result.output)
    endpoints = [r["endpoint"] for r in data]
    assert endpoints == sorted(endpoints)

def test_json_sort_match_is_noop(self, invoke):
    # --sort match with --json: order should be insertion order (url_map order)
    result = invoke(["routes", "--json", "--sort", "match"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert isinstance(data, list)  # at minimum, valid JSON and no crash
```

### Gap 2 — `no_content()` called outside app context (LOW priority)

`no_content()` calls `current_app.response_class`. No test verifies the error raised when called outside an application context. While this is the expected Flask behaviour for all `current_app` users and not a defect, adding a test would pin the failure mode explicitly.

### Gap 3 — Custom `response_class` subclass (LOW priority)

`test_uses_app_response_class` checks the default `flask.Response`. No test sets `app.response_class = MyResponse` and confirms `no_content()` returns an instance of `MyResponse`. The implementation is correct (`current_app.response_class`), but a test would provide a regression guard.

---

## Existing Test Compatibility

All 6 new `TestRoutes` tests use the same `invoke` / `runner` fixtures as the existing tests. No fixtures were modified. The new tests do not alter the shared `app` fixture, so existing tests remain isolated.

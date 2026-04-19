# PR Summary

## One-Line Description

Add `--json` flag to `flask routes` command for machine-readable route table output, and add `flask.no_content()` helper returning HTTP 204.

## Commit Type

`feat` — two additive, backwards-compatible features targeting Flask 3.2.0.

## Changed Files

| File | Role |
|------|------|
| `src/flask/cli.py` | Core change — adds `--json` / `output_json` parameter to `routes_command` |
| `src/flask/helpers.py` | Secondary change — adds `no_content()` helper function |
| `src/flask/__init__.py` | Re-exports `no_content` from the public API |
| `tests/test_cli.py` | 6 new tests covering the `--json` flag |
| `tests/test_helpers.py` | 3 new tests covering `no_content()` |
| `CHANGES.rst` | Changelog entry for the `--json` flag |

## CHANGES.rst Entry

```
-   The ``flask routes`` command has a ``--json`` flag to output the route
    table as a JSON array, suitable for scripting and tooling.
```

## Suggested Conventional Commit Message

```
feat(cli): add --json flag to flask routes for machine-readable output

Also adds flask.no_content() helper to return HTTP 204 responses.
```

## Scope

- No breaking changes. All existing `flask routes` invocations are unaffected.
- No new dependencies. Uses stdlib `json` module only.
- `no_content()` is fully additive to the public API surface.

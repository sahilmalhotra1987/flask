# Maintainer Review Checklist

Use this checklist when reviewing the PR. Items marked REQUIRED must pass before merge. Items marked SUGGESTED are improvement opportunities.

---

## Code Quality

- [ ] **REQUIRED** `import json` is placed correctly in alphabetical order among stdlib imports in `cli.py`.
- [ ] **REQUIRED** `"output_json"` alias on `@click.option("--json", ...)` avoids shadowing the stdlib `json` module name.
- [ ] **REQUIRED** Shared variable hoist (`ignored_methods`, `host_matching`, `has_domain`) computed before branch split — confirm it is semantically equivalent for the empty-rules text path.
- [ ] **REQUIRED** JSON path returns early (`return`) before the `if not rules:` text path check — no duplicate output possible.
- [ ] **REQUIRED** `no_content()` uses `current_app.response_class`, not a hardcoded `Response` import — allows subclassing.
- [ ] **REQUIRED** `no_content` exported in `src/flask/__init__.py` with `as no_content` form for re-export visibility.
- [ ] **REQUIRED** `from __future__ import annotations` present at top of all modified `.py` files.

## Type Safety

- [ ] **REQUIRED** `output_json: bool` annotated on `routes_command`.
- [ ] **REQUIRED** `data: list[dict[str, t.Any]]` and `sort_key_map: dict[str, t.Callable[[dict[str, t.Any]], str]]` explicitly annotated.
- [ ] **REQUIRED** `no_content() -> Response` fully annotated.
- [ ] **REQUIRED** No new `# type: ignore` suppressions added.
- [ ] **SUGGESTED** Consider replacing `dict[str, t.Any]` with a `TypedDict` (`RouteEntry`) for the JSON route entries — would make the schema explicit and catch key typos at type-check time.

## Docstrings

- [ ] **REQUIRED** `routes_command` docstring updated with `.. versionchanged:: 3.2` tag and `:param output_json:` entry.
- [ ] **REQUIRED** `no_content()` docstring includes usage example, `.. versionadded:: 3.2`, and description of intended use case.
- [ ] **SUGGESTED** Add a note to the `--json` option's help string that `--sort match` is not supported in JSON mode.

## Test Coverage

- [ ] **REQUIRED** All 6 new `TestRoutes` JSON tests pass independently and do not affect existing `TestRoutes` tests.
- [ ] **REQUIRED** All 3 new `TestNoContent` tests pass.
- [ ] **REQUIRED** Full test suite (`python -m pytest`) passes — not just the new test file.
- [ ] **SUGGESTED** Add `test_json_sort_endpoint` and `test_json_sort_methods` to cover the sort interaction with `--json`.
- [ ] **SUGGESTED** Add `test_json_sort_match_noop` to document (and pin) the silent no-op behaviour.

## Behaviour Gaps to Decide

- [ ] **REQUIRED (decision)** `--sort match --json`: currently a silent no-op (sort is skipped). Decide: keep silent no-op, emit a warning, or raise a `UsageError`. Document the decision in code or help text.
- [ ] **SUGGESTED** The JSON schema (`endpoint`, `methods`, `rule`, optional `host`/`subdomain`) is implicit. Consider adding a brief schema description to `docs/cli.rst` or the function docstring.

## Documentation

- [ ] **REQUIRED** `CHANGES.rst` entry is present and follows existing bullet style.
- [ ] **SUGGESTED** `docs/cli.rst` does not mention the `--json` flag. The CLI reference page should be updated before merge so the public documentation matches the new feature.
- [ ] **SUGGESTED** `no_content()` is not mentioned in `docs/api.rst` helpers section. Add a reference.

## Security

- [ ] **REQUIRED** JSON output is produced by `json.dumps` (stdlib) — no user-controlled format strings, no injection vectors.
- [ ] **REQUIRED** Route data (`rule.endpoint`, `rule.rule`, `rule.methods`, `rule.host`, `rule.subdomain`) comes from the app's own URL map, not from request input — no sanitization needed.
- [ ] **REQUIRED** `no_content()` returns a fixed 204 with no body — no XSS, injection, or information-disclosure surface.

## CI / Platform Compatibility

- [ ] **REQUIRED** `json` is stdlib — no new dependency added, `uv.lock` unchanged.
- [ ] **REQUIRED** `sorted()` on `rule.methods` (a `set`) produces deterministic alphabetical output on all Python versions (3.10–3.14) and PyPy 3.11.
- [ ] **REQUIRED** `click.echo(json.dumps(...))` behaves identically on Linux, Windows, macOS — no platform-specific newline issues (Click handles line endings).

---

## Quick-Merge Blockers

If any of these are true, do NOT merge:

1. `python -m pytest` fails on any supported Python version.
2. `mypy --strict` or `pyright` reports new errors.
3. `ruff check` reports new violations.
4. `docs/cli.rst` is not updated (or maintainer explicitly defers to a follow-up PR).
5. The `--sort match --json` behaviour is undocumented and no decision has been recorded.

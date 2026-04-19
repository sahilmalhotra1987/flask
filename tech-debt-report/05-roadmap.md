# Technical Debt Roadmap

---

## Effort Estimates Legend

| Label | Effort |
|---|---|
| XS | < 1 hour, single file, no design decision |
| S | 1–4 hours, 1–2 files, clear solution |
| M | 1–2 days, multiple files, requires design |
| L | 3–5 days, cross-cutting, needs testing |
| XL | 1–2 weeks, architectural, needs RFC |

---

## Phase 1 — Quick Wins

These tasks have zero architectural risk, clear before/after, and can be completed independently.

| Task | File | Line(s) | Effort | Impact |
|---|---|---|---|---|
| Fix `stacklevel=1` → `stacklevel=2` in `should_ignore_error` deprecation warning | `app.py` | 1,007 | XS | Users see correct warning location |
| Remove `should_ignore_error` deprecated stub and all checks (target: Flask 3.3) | `sansio/app.py:925`, `app.py:999–1009`, `app.py:1609–1614` | S | Removes dead code from hot path (every request) |
| Document each `# type: ignore` in `sessions.py` with inline reason comment | `sessions.py` | 30, 173–221 | XS | Prevents future devs from removing suppression accidentally |
| Guard `BaseExceptionGroup` with `sys.version_info >= (3, 11)` instead of `# noqa: F821` | `helpers.py` | 680 | XS | Removes silent version-compat bomb |
| Align `redirect()` default `code` documentation between `helpers.py` and `sansio/app.py` | `helpers.py:254`, `sansio/app.py:936` | XS | Eliminates doc inconsistency (302 vs 303) |
| Remove `__init_subclass__` backward-compat shim (target: Flask 4.0) | `app.py:254–307` | S | Removes 55 lines of metaclass-like reflection logic |
| Add `# type: ignore` reason comments to all 19 suppressions in `app.py` | `app.py` | S | Audit trail for each suppression |

---

## Phase 2 — Structural Improvements

These tasks improve the internal structure without changing the public API.

| Task | File(s) | Effort | Impact |
|---|---|---|---|
| Break `generate_guide.py:create_guide_files()` into per-file writer functions | `generate_guide.py` | S | Reduces 2,925-line function to ~13 functions of ~50 lines each; enables targeted guide updates |
| Add smoke test for `generate_guide.py` that verifies all 13 files are created with non-zero content | `tests/test_guide_generator.py` (new) | S | First test coverage for largest untested file |
| Extract `app.py:make_response()` tuple-unpacking into `_normalize_view_return(rv)` helper | `app.py:1270–1340` | S | Reduces `make_response` from 141 → ~80 lines; eliminates 4 `type: ignore[misc]` |
| Extract CLI app-loading chain into `_app_loader.py` | `cli.py:41–350` | M | Consolidates `find_best_app`, `find_app_by_string`, `locate_app`, `load_app` into single entry point with clear error messages |
| Add dedicated test file for `sessions.py` | `tests/test_sessions.py` (new) | M | Covers `SecureCookieSession`, `NullSession`, `SessionInterface` cookie methods |
| Add dedicated test file for `wrappers.py` | `tests/test_wrappers.py` (new) | S | Covers `Request.max_content_length`, `Response` content-type logic |
| Add dedicated test file for `debughelpers.py` | `tests/test_debughelpers.py` (new) | S | Covers `explain_template_loading_attempts`, `DebugFilesKeyError` |
| Introduce typed config accessor to eliminate `type: ignore[no-any-return]` repetition in `sessions.py` | `config.py`, `sessions.py` | M | Removes 8 identical `type: ignore` suppressions; improves IDE autocompletion |
| Document `FlaskClient` app-context lifecycle in `testing.py` inline comments | `testing.py` | XS | Prevents future regressions in test teardown logic |

---

## Phase 3 — Architecture Debt

These tasks require design decisions and cross-module coordination.

| Task | Files Affected | Effort | Impact |
|---|---|---|---|
| Complete sansio separation: move all remaining WSGI-specific code out of `sansio/app.py` | `sansio/app.py`, `app.py` | XL | Enables non-WSGI (ASGI, serverless) Flask deployments using only the sansio layer |
| Reduce `App.__init__` and `Flask.__init__` 11-parameter signatures via config dataclass | `sansio/app.py`, `app.py` | L | Enables named-config construction, improves testability, eliminates long positional arg lists |
| Extract `Router` from `App` / `Scaffold` | `sansio/app.py`, `sansio/scaffold.py` | XL | Shrinks god classes from 38 → ~25 methods; makes URL rule management independently testable |
| Extract `ErrorRegistry` from `App` | `sansio/app.py` | L | Isolates error handler registration and lookup (`_find_error_handler`, `register_error_handler`) |
| Reduce `send_file()` parameters by introducing `SendFileOptions` dataclass | `helpers.py:417` | M | Reduces 8-parameter signature; enables IDE type hints on options |
| Audit and eliminate all 89 `type: ignore` suppressions (or document unavoidable ones) | all source files | L | Establishes clear type safety baseline; some may reveal hidden runtime risks |

---

## Prevention Practices

These practices prevent new debt from accumulating. Recommend adding to `CONTRIBUTING` or enforcing via CI.

1. **No new `type: ignore` without a comment.** Enforce via a pre-commit hook that rejects bare `# type: ignore` without an inline explanation.

2. **Function length gate.** Add a `flake8` or `ruff` rule (e.g., `max-function-length = 80`) to CI. Current threshold violations are known; new ones should be blocked.

3. **Nesting depth gate.** Add `flake8-cognitive-complexity` with a limit of 12 (current worst-case is `make_response` which would score ~18). Enforce in CI on new code.

4. **Mandatory test file for every new source module.** PR checklist item: "Does this PR introduce a new `.py` file? If so, is there a corresponding `test_<name>.py`?"

5. **Deprecation removal dates in code.** Replace freeform "will be removed in Flask X.Y" warning strings with a constant: `_REMOVE_IN = "Flask 4.0"` so version searches are machine-readable.

6. **`generate_guide.py` as a build artifact, not a source file.** Move it to a `scripts/` directory, add a `Makefile` target, and add CI validation that running the script produces output matching committed guide files.

7. **God class guard.** Flag any class exceeding 25 methods in PR review. The current 4 god classes are grandfathered; new code should not add to them.

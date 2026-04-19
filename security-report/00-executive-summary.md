# Security Audit: `--json` Flag for `flask routes` CLI Command

**File audited:** `flask/src/flask/cli.py`, lines 1048–1144 (`routes_command`)
**Change scope:** Added `--json` / `output_json` flag that serializes the route table via `json.dumps` and emits it with `click.echo`.
**Audit date:** 2026-04-19
**Verdict:** PASS

---

## Finding 1 — Information Disclosure

**Risk level: LOW (acceptable)**

The JSON output exposes `endpoint`, `methods`, `rule`, and optionally `host` or `subdomain`. These are exactly the same fields rendered in the existing text table. No new data surface is introduced. All of these values are developer-defined at app construction time and are already visible via `flask routes` without `--json`. This command is a developer/ops CLI tool, not a runtime API endpoint, so disclosure of route structure to the operator running the command is by design.

No new information is exposed by the JSON format that was not already exposed by the text format.

---

## Finding 2 — Injection

**Risk level: NONE**

All serialized values (`rule.endpoint`, `rule.methods`, `rule.rule`, `rule.host`, `rule.subdomain`) originate from `current_app.url_map`, which is populated exclusively by developer-authored `@app.route` decorators and blueprint registrations at import time. None of these fields accept runtime user input. `json.dumps` from the Python standard library handles escaping automatically; there is no manual string interpolation into the JSON output. No injection vector exists.

---

## Finding 3 — Denial of Service

**Risk level: LOW (negligible)**

`json.dumps(data, indent=2)` serializes a list of dicts proportional to the number of registered routes. In any realistic Flask application, route counts are in the tens to low hundreds. Even a pathologically large app with thousands of routes would produce output measurable in kilobytes, not megabytes. The `iter_rules()` call is a standard Werkzeug iterator with no unbounded side effects. No DoS vector exists in practice; the attack surface is limited to a developer's own machine running a CLI tool.

---

## Finding 4 — Secret Leakage

**Risk level: LOW (no actionable risk)**

`rule.host` and `rule.subdomain` are set by the developer in `@app.route(host=...)` or blueprint `subdomain=` arguments. These are structural routing parameters, not secrets. Flask's design does not read these values from environment variables or application config at route-registration time. There is no mechanism by which a `SECRET_KEY`, database URL, or other sensitive config value would flow into `url_map` fields. Risk is negligible.

---

## Finding 5 — CLI Flag Interaction (`--json` + `--sort` / `--all-methods`)

**Risk level: NONE**

When `output_json` is `True`, the function enters the JSON branch, applies `--all-methods` filtering correctly (`ignored_methods = set() if all_methods else {"HEAD", "OPTIONS"}`), and returns early — the `--sort` flag is silently ignored in JSON mode (sorting is not applied). This is a minor UX inconsistency (a user might expect `--sort` to order the JSON array) but carries no security implication. The combination of flags does not produce unsafe output, crash the process, or bypass any filtering logic.

---

## Finding 6 — Unicode Safety of `click.echo(json.dumps(...))`

**Risk level: NONE**

`json.dumps` by default uses `ensure_ascii=True`, which means all non-ASCII characters in endpoint names, hostnames, or route rules are escaped to `\uXXXX` sequences. This is the safest possible behavior for terminal output: no raw Unicode escape sequences, no terminal control character injection, no encoding errors on narrow terminals. If a future change adds `ensure_ascii=False`, that should be re-audited for terminal injection risk, but the current implementation is safe.

---

## Summary

| Risk Area | Verdict | Notes |
|---|---|---|
| Information disclosure | PASS | Same data as text table; CLI tool by design |
| Injection | PASS | All data is developer-defined; `json.dumps` escapes correctly |
| Denial of service | PASS | Route counts are bounded; output is proportional |
| Secret leakage | PASS | `url_map` fields do not contain config secrets |
| Flag interaction | PASS | Minor UX gap (`--sort` silently ignored), no security impact |
| Unicode / output safety | PASS | `ensure_ascii=True` default prevents terminal injection |

**Overall verdict: PASS.** The `--json` flag implementation is secure. No changes are required before merging.

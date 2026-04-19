# Prioritized Action Plan

**Audit Date:** 2026-04-18
**Zero prose — action items only.**

---

## P0 — Fix Immediately (Security / CI Gate Missing)

| # | Action | File to Change | Command / Detail |
|---|---|---|---|
| P0-1 | Add `pip-audit` to CI pipeline as a required check | `.github/workflows/*.yml` (new step) | `uv export --no-dev --format requirements-txt \| pip-audit -r /dev/stdin --desc` |
| P0-2 | Add `uv lock --check` to CI to detect lock drift | `.github/workflows/*.yml` | `uv lock --check` — fails if `uv.lock` is out of sync with `pyproject.toml` |
| P0-3 | Document that `DEBUG=False` must be enforced in production | `SECURITY.md` or deployment docs | werkzeug debugger has historical CVE history; no code change needed, but enforce via config |

---

## P1 — Fix This Sprint (Version & Tooling Hygiene)

| # | Action | File to Change | Command / Detail |
|---|---|---|---|
| P1-1 | Evaluate Sphinx 9 migration; remove `sphinx<9` cap if tests pass | `pyproject.toml` [dependency-groups.docs] | Remove `sphinx<9` constraint; run `uv add --group docs "sphinx>=9"` on a branch and test `tox -e docs` |
| P1-2 | Update `pytest` to latest 9.x minor | `pyproject.toml` [dependency-groups.tests] | `uv add --group tests "pytest>=9.1"` then `uv lock -U` |
| P1-3 | Verify `starlette==1.0.0` is intentional (new major) | `uv.lock` / CI tests | Run `tox -e py3.13` and inspect ASGI tests; if tests pass, accept; if pinned for a reason, add a comment |
| P1-4 | Verify `cffi 2.0.0` / `pycparser 3.0` compatibility chain | Transitive | Both are new majors; run `python -c "from cryptography.hazmat.primitives import hashes"` in CI against locked env |
| P1-5 | Consolidate sphinx version duality | `pyproject.toml` | Add `python_requires >= 3.11` marker to docs group or keep until Python 3.10 EOL (Oct 2026); schedule removal for Nov 2026 |

---

## P2 — Schedule (Automation & Future-Proofing)

| # | Action | File to Create/Change | Command / Detail |
|---|---|---|---|
| P2-1 | Add Dependabot config for pip ecosystem | `.github/dependabot.yml` | See template below |
| P2-2 | Add Dependabot config for GitHub Actions | `.github/dependabot.yml` | Include `github-actions` ecosystem alongside pip |
| P2-3 | Add SBOM generation step to release workflow | `.github/workflows/release.yml` | `pip-audit --format cyclonedx-json -o sbom.json` or `cyclonedx-bom` |
| P2-4 | Automate `uv lock -U` on a weekly schedule | `.github/workflows/update-lock.yml` | Can use `tox -e update-requirements` on a cron trigger |
| P2-5 | Pin `flit_core` upper bound review | `pyproject.toml` [build-system] | `flit_core>=3.11,<4` will block flit_core 4.x when released — review before flit_core 4.0 release |
| P2-6 | Clarify `librt` package purpose | `pyproject.toml` or inline comment | Determine whether it is a direct or purely transitive dependency; add a comment if intentional |
| P2-7 | Schedule Python 3.10 drop planning | Project roadmap | Python 3.10 EOL is October 2026; after that, drop `python_full_version < '3.11'` version-split markers and simplify docs/sphinx pinning |

---

## Automation Checklist

- [ ] `pip-audit` step added to CI (P0-1)
- [ ] `uv lock --check` step added to CI (P0-2)
- [ ] `.github/dependabot.yml` created for `pip` and `github-actions` (P2-1, P2-2)
- [ ] Weekly `uv lock -U` cron workflow created (P2-4)
- [ ] SBOM generation added to release workflow (P2-3)
- [ ] Sphinx 9 migration branch opened (P1-1)
- [ ] pytest updated to 9.1.x (P1-2)

---

## Dependabot Config Template (P2-1 / P2-2)

Create `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: "pip"
    directory: "/flask"
    schedule:
      interval: "weekly"
    groups:
      pallets-core:
        patterns:
          - "werkzeug"
          - "jinja2"
          - "markupsafe"
          - "click"
          - "itsdangerous"
          - "blinker"
    ignore:
      - dependency-name: "sphinx"
        versions: [">=9"]   # remove after P1-1 is complete

  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
```

---

## pip-audit CI Step Template (P0-1)

Add to `.github/workflows/tests.yml`:

```yaml
- name: Audit dependencies for CVEs
  run: |
    pip install pip-audit
    uv export --no-dev --format requirements-txt > /tmp/prod-reqs.txt
    pip-audit -r /tmp/prod-reqs.txt --desc --strict
```

---

## uv lock integrity check template (P0-2)

```yaml
- name: Verify lockfile is up to date
  run: uv lock --check
```

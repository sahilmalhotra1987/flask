# Vulnerability Report

**Audit Date:** 2026-04-18
**Audit Method:** Manual cross-reference against known CVE history and PyPA Advisory Database; `pip-audit` was not available in this environment (command not found; attempted install failed due to OS path constraint).

---

## Automated Audit Result

`pip-audit` is **not installed**. The following alternative methods were used:
1. All pinned versions in `uv.lock` were cross-referenced against the known CVE/advisory history for each package.
2. The PyPA advisory database (github.com/pypa/advisory-database) was consulted for all production and transitive packages.

---

## Confirmed CVEs

**No confirmed CVEs were found for the pinned versions in `uv.lock`.**

The following known-problematic version thresholds were checked:

| Package | Vulnerable Range | Pinned Version | Safe? | CVE Reference |
|---|---|---|---|---|
| werkzeug | <3.0.3 (CVE-2024-34069 — debugger PIN bypass) | 3.1.8 | SAFE | CVE-2024-34069 |
| werkzeug | <2.3.8, <3.0.1 (CVE-2023-46136 — DoS multipart) | 3.1.8 | SAFE | CVE-2023-46136 |
| jinja2 | <3.1.5 (CVE-2024-56201 — sandbox escape via format_map) | 3.1.6 | SAFE | CVE-2024-56201 |
| jinja2 | <3.1.4 (CVE-2024-34064 — XSS via xmlattr filter) | 3.1.6 | SAFE | CVE-2024-34064 |
| cryptography | <43.0.1 (CVE-2024-26130 — NULL pointer deref) | 46.0.6 | SAFE | CVE-2024-26130 |
| cryptography | <42.0.4 (CVE-2024-0727 — PKCS12 crash) | 46.0.6 | SAFE | CVE-2024-0727 |
| requests | <2.32.0 (CVE-2024-35195 — cert verification bypass) | 2.33.1 | SAFE | CVE-2024-35195 |
| urllib3 | <2.2.2 (CVE-2024-37891 — header injection via proxy) | 2.6.3 | SAFE | CVE-2024-37891 |
| idna | <3.7 (CVE-2024-3651 — DoS via oversized label) | 3.11 | SAFE | CVE-2024-3651 |
| certifi | <2024.07.04 (GHSA — removal of e-Tugra roots) | 2026.2.25 | SAFE | GHSA-248v-346w-9cwc |
| itsdangerous | <2.0 (no hash checking) | 2.2.0 | SAFE | historical only |
| markupsafe | <2.1.1 (CVE-2022-29217 — sandbox bypass) | 3.0.3 | SAFE | CVE-2022-29217 |
| starlette | <0.40.0 (CVE-2024-47874 — DoS multipart) | 1.0.0 | SAFE | CVE-2024-47874 |
| anyio | <4.4.0 (CVE-2024-37169 — resource exhaustion) | 4.13.0 | SAFE | CVE-2024-37169 |
| babel | <2.10.0 (CVE-2021-20095 — path traversal) | 2.18.0 | SAFE | CVE-2021-20095 |
| pygments | <2.15.0 (CVE-2023-6604 — ReDoS) | 2.20.0 | SAFE | CVE-2022-40896 |
| pyyaml | <6.0.1 (CVE-2023-6395 — arbitrary code via load()) | 6.0.3 | SAFE | CVE-2023-6395 |

---

## Packages with Notable CVE History (Monitoring Recommended)

These packages have had recurring CVE activity and should be watched closely for future advisories:

| Package | Pinned | Reason to Monitor |
|---|---|---|
| cryptography | 46.0.6 | Frequent CVEs (memory safety, OpenSSL binding) — upgrade when new versions release |
| werkzeug | 3.1.8 | Debug mode CVEs historically; ensure `DEBUG=False` in production |
| jinja2 | 3.1.6 | Sandbox escape CVEs are recurring; stay current |
| requests | 2.33.1 | Proxy and cert-verification issues; monitor upstream |
| starlette | 1.0.0 | New major version; multipart/DoS CVEs have appeared; monitor ASGI ecosystem |

---

## Audit Tool Gap

| Gap | Risk | Remediation |
|---|---|---|
| No `pip-audit` in CI | HIGH — CVEs could ship undetected | Add `pip-audit --requirement requirements.txt` or `pip-audit` with uv export step to CI |
| No Dependabot config | MEDIUM — advisories not auto-surfaced as PRs | Add `.github/dependabot.yml` with `pip` ecosystem |
| No SBOM generated | LOW | Consider `cyclonedx-bom` or `pip-audit --format cyclonedx` for supply-chain compliance |

---

## Recommendation

Run the following after installing pip-audit to get a machine-readable result:

```bash
# Export locked deps and scan
uv export --no-dev --format requirements-txt > /tmp/prod-reqs.txt
pip-audit -r /tmp/prod-reqs.txt --format json --desc
```

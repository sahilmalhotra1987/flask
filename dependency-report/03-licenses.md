# License Report

**Audit Date:** 2026-04-18
**Project License:** BSD-3-Clause (declared in `pyproject.toml`, file `LICENSE.txt`)

---

## Compatibility Summary

BSD-3-Clause is a permissive license. It is compatible with:
- MIT, BSD-2-Clause, BSD-3-Clause (same family)
- Apache-2.0 (compatible in most jurisdictions; one-way: Apache-2.0 code can be used in BSD projects but not vice-versa in some interpretations — no practical issue here)
- ISC, PSF (permissive)

BSD-3-Clause is **not compatible as a downstream consumer** of:
- GPL-2.0, GPL-3.0, LGPL (copyleft — would require relicensing the whole project)
- AGPL-3.0 (network copyleft)
- SSPL (MongoDB-style copyleft)

---

## Production Dependency Licenses

These packages ship with Flask when installed by end users.

| Package | Version | License | Compatible with BSD-3-Clause? | Notes |
|---|---|---|---|---|
| blinker | 1.9.0 | MIT | YES | Pallets-eco project |
| click | 8.3.2 | BSD-3-Clause | YES | Pallets project |
| itsdangerous | 2.2.0 | BSD-3-Clause | YES | Pallets project |
| jinja2 | 3.1.6 | BSD-3-Clause | YES | Pallets project |
| markupsafe | 3.0.3 | BSD-3-Clause | YES | Pallets project |
| werkzeug | 3.1.8 | BSD-3-Clause | YES | Pallets project |

**Optional production extras:**

| Package | Version | License | Compatible? | Notes |
|---|---|---|---|---|
| asgiref | 3.11.1 | BSD-3-Clause | YES | Django Software Foundation |
| python-dotenv | 1.2.2 | BSD-3-Clause | YES | |

---

## Dev / CI Dependency Licenses

These packages are never shipped to end users. Copyleft dev tools do not affect the project's license obligations to consumers, but GPL dev tools cannot be re-bundled into commercial closed-source CI pipelines.

| Package | Version | License | Compatible? | Notes |
|---|---|---|---|---|
| ruff | 0.15.9 | MIT | YES | Linter/formatter |
| tox | 4.52.0 | MIT | YES | |
| tox-uv | 1.34.0 | MIT | YES | |
| tox-uv-bare | 1.34.0 | MIT | YES | |
| pytest | 9.0.2 | MIT | YES | |
| pre-commit | 4.5.1 | MIT | YES | |
| pre-commit-uv | 4.2.1 | MIT | YES | |
| mypy | 1.20.0 | MIT | YES | |
| pyright | 1.1.408 | MIT | YES | Microsoft |
| cryptography | 46.0.6 | Apache-2.0 OR BSD-3-Clause | YES | Dual-licensed |
| greenlet | 3.3.2 | MIT | YES | |
| types-contextvars | 2.4.7.3 | Apache-2.0 | YES | typeshed stub |
| types-dataclasses | 0.6.6 | Apache-2.0 | YES | typeshed stub |
| cfgv | 3.5.0 | MIT | YES | |
| identify | 2.6.18 | MIT | YES | |
| nodeenv | 1.10.0 | BSD-3-Clause | YES | |
| virtualenv | 21.2.0 | MIT | YES | |
| filelock | 3.25.2 | Unlicense | YES | Public domain equivalent |
| platformdirs | 4.9.4 | MIT | YES | |
| pathspec | 1.0.4 | MPL-2.0 | YES | MPL-2.0 is file-level copyleft only; no conflict for a dev tool |
| distlib | 0.4.0 | PSF-2.0 | YES | |
| packaging | 26.0 | Apache-2.0 OR BSD-3-Clause | YES | |
| tomli | 2.4.1 | MIT | YES | |
| tomli-w | 1.2.0 | MIT | YES | |
| pluggy | 1.6.0 | MIT | YES | |
| iniconfig | 2.3.0 | MIT | YES | |
| pyproject-api | 1.10.0 | MIT | YES | |
| cachetools | 7.0.5 | MIT | YES | |
| gha-update | 0.2.0 | MIT | YES | |
| python-discovery | 1.2.1 | MIT | YES | |

---

## Docs Dependency Licenses

| Package | Version | License | Compatible? | Notes |
|---|---|---|---|---|
| sphinx | 8.1.3 / 8.2.3 | BSD-2-Clause | YES | |
| alabaster | 1.0.0 | BSD-3-Clause | YES | |
| babel | 2.18.0 | BSD-3-Clause | YES | |
| pallets-sphinx-themes | 2.5.0 | BSD-3-Clause | YES | Pallets project |
| sphinx-tabs | 3.5.0 | MIT | YES | |
| sphinxcontrib-log-cabinet | 1.0.1 | MIT | YES | |
| sphinxcontrib-applehelp | 2.0.0 | BSD-2-Clause | YES | |
| sphinxcontrib-devhelp | 2.0.0 | BSD-2-Clause | YES | |
| sphinxcontrib-htmlhelp | 2.1.0 | BSD-2-Clause | YES | |
| sphinxcontrib-jsmath | 1.0.1 | BSD-2-Clause | YES | |
| sphinxcontrib-qthelp | 2.0.0 | BSD-2-Clause | YES | |
| sphinxcontrib-serializinghtml | 2.0.0 | BSD-2-Clause | YES | |
| sphinx-autobuild | 2024.10.3 / 2025.8.25 | MIT | YES | |
| sphinx-notfound-page | 1.1.0 | MIT | YES | |
| docutils | 0.21.2 | public domain / BSD-2-Clause / GPL-2.0+ | WARN | See note below |
| pygments | 2.20.0 | BSD-2-Clause | YES | |
| imagesize | 2.0.0 | MIT | YES | |
| snowballstemmer | 3.0.1 | BSD-3-Clause | YES | |
| roman-numerals | 4.1.0 | MIT | YES | |
| roman-numerals-py | 4.1.0 | MIT | YES | |

---

## Transitive / Runtime Utility Licenses

| Package | Version | License | Compatible? | Notes |
|---|---|---|---|---|
| cffi | 2.0.0 | MIT | YES | |
| pycparser | 3.0 | BSD-3-Clause | YES | |
| requests | 2.33.1 | Apache-2.0 | YES | |
| urllib3 | 2.6.3 | MIT | YES | |
| certifi | 2026.2.25 | MPL-2.0 | YES | File-level copyleft only; no conflict |
| charset-normalizer | 3.4.7 | MIT | YES | |
| idna | 3.11 | BSD-3-Clause | YES | |
| anyio | 4.13.0 | MIT | YES | |
| exceptiongroup | 1.3.1 | MIT | YES | |
| typing-extensions | 4.15.0 | PSF-2.0 | YES | |
| httpx | 0.28.1 | BSD-3-Clause | YES | |
| httpcore | 1.0.9 | BSD-3-Clause | YES | |
| h11 | 0.16.0 | MIT | YES | |
| starlette | 1.0.0 | BSD-3-Clause | YES | |
| uvicorn | 0.43.0 | BSD-3-Clause | YES | |
| watchfiles | 1.1.1 | MIT | YES | |
| websockets | 16.0 | BSD-3-Clause | YES | |
| librt | 0.8.1 | MIT | YES | |
| colorama | 0.4.6 | BSD-3-Clause | YES | |
| mypy-extensions | 1.1.0 | MIT | YES | |
| uv | 0.11.3 | MIT OR Apache-2.0 | YES | |

---

## License Conflicts

**No license conflicts detected.** All production and transitive dependencies use permissive licenses (MIT, BSD-2/3-Clause, Apache-2.0, ISC, PSF, MPL-2.0).

---

## Warnings

### docutils (docs group only)
- docutils uses a **combined license**: parts are public domain, parts BSD, and parts GPL-2.0+
- The GPL-2.0+ portions are in `docutils/test/` (not installed) and some utility scripts
- The installed `docutils` package as distributed on PyPI for end-user use is effectively BSD — this is a well-known ambiguity
- **Impact for Flask:** docutils is a **docs-only** dev dependency; it is never shipped with Flask to end users. No license obligation is created for Flask or its users.
- **Recommendation:** No action required; document this annotation for legal review if Flask docs tooling is ever bundled in a commercial product.

---

## Unclear / Unverified Licenses

| Package | Pinned | Concern |
|---|---|---|
| librt | 0.8.1 | Unusual package name; exists on PyPI as a Linux runtime shim; appears MIT but verify the exact PyPI record if this package causes confusion |

---

## Recommendation

The Flask project's dependency tree is **license-clean** for all packages that ship to end users. All production and optional dependencies are BSD-3-Clause or MIT. The docs toolchain docutils GPL ambiguity is a non-issue since docs tools are never distributed with Flask.

No changes to dependency selection are required for license compliance.

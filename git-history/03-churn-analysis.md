# Churn Analysis

## Files by Commit Count

| File | Commits | Notes |
|---|---|---|
| `app.py` | 6 | Most-changed file; all changes on `hf/main` branch |
| `README.md` | 4 | Metadata-only changes (SDK version, emoji, color) |
| `requirements.txt` | 2 | Initial add + one trim |
| `.gitattributes` | 1 | Git LFS rules; never touched again |
| `Documents/techjockey/src/pages/Home.js` | 1 | Single add on orphan `master` branch |

Total tracked files: 5
Total commits: 12 (11 on `hf/main`, 1 on `master`)

---

## Churn by Time Period

| Period | Commits | Files Changed | Lines Added | Lines Removed | Notes |
|---|---|---|---|---|---|
| 2025-03-12 | 1 | 1 | 577 | 0 | Techjockey React commit on `master` |
| 2026-02-16 13:12–13:14 UTC | 3 | 3 | 135 | 0 | Initial HF Space scaffold (app + requirements + README) |
| 2026-02-16 13:19 UTC | 1 | 2 | 15 | 2 | Gradio 5 migration |
| 2026-02-16 13:34 UTC | 1 | 1 | 55 | 32 | `parse_history()` refactor + API hardening |
| 2026-02-16 13:44–13:48 UTC | 2 | 1 | 12 | 5 | Minor patches to `app.py` |
| 2026-02-17 05:38 UTC | 1 | 1 | 10 | 2 | ZeroGPU decorator |

The entire HF Space development spans less than 17 hours. There has been no activity after 2026-02-17.

---

## Frequently Co-Changed Files

| File Pair | Times Changed Together | Commits |
|---|---|---|
| `app.py` + `README.md` | 1 | `a0f9e43` (Gradio 5 upgrade) |
| `README.md` + `requirements.txt` | 0 | Changed in adjacent but separate commits |
| `app.py` (solo) | 5 | `7e766ad`, `b8c8932`, `8044a91`, `0428767`, `277270b` |
| `README.md` (solo) | 3 | `a9cbe66`, `86eaec3`, and via `a0f9e43` partial |

`app.py` is the only file with meaningful solo churn. All other files are stable after their initial commit or change only with metadata updates.

---

## Interpretation

- **Single-file project:** Nearly all meaningful work happened in `app.py`. The rest of the repo is infrastructure (`requirements.txt`, `README.md`) or a detached artifact (`Home.js`).
- **Burst development pattern:** All 11 HF Space commits happened in a 17-hour window. This is consistent with a focused session to get a working deployment up and then stopping. There is no evidence of ongoing iterative development in this git history.
- **No hotspot risk:** With only one file ever changing substantively, there is no traditional churn hotspot concern. The entire codebase is essentially one file.
- **The `master` branch is dead:** The single React commit on `master` was never followed by any further commits. It represents an abandoned or relocated project.
- **Phase 1 only:** Based on commit messages and `PHASE` config values, this git history captures only Phase 1 of a multi-phase experiment. Phases 2–6 (documented in project memory notes) are not present in this repository's history, suggesting they were deployed separately or to a different branch/space.

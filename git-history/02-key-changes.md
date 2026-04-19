# Key Changes

## 5 Most Significant Changes, Chronologically

---

### 1. React Homepage for Techjockey (Unrelated Project)
- **Commit:** `e9d28ae`
- **Date:** 2025-03-12
- **Author:** sahilmalhotra1987 (local)
- **Lines added/removed:** +577 / 0
- **What changed:** A complete React homepage component (`Documents/techjockey/src/pages/Home.js`) was added to the `master` branch. It includes a hero section with gradient overlay and search bar, a product carousel (react-slick), category grid, product cards with star ratings, and an enterprise section — all styled with MUI components and styled-components.
- **Why (from message):** "stable version 1: Complete homepage with hero section, carousel, categories, products and enterprise section"
- **Impact:** This commit is an isolated artifact on `master`. It has no connection to the HF Space work. It represents a separate project (a software marketplace UI clone) that was apparently paused after this single commit.

---

### 2. Phase 1 Baseline App — Initial Deployment
- **Commit:** `7e766ad`
- **Date:** 2026-02-16 13:12 UTC
- **Author:** Malhotra (HF)
- **Lines added/removed:** +116 / 0
- **What changed:** The entire `app.py` was created from scratch. Established the core architecture: a `MODEL_CONFIG` dict for phase tracking, FP16 model loading, a `generate_response()` function returning structured JSON metrics (inference time, token counts, tokens/sec), a Gradio ChatInterface tab, and a raw API tab for benchmark scripts.
- **Why:** First deployment of the Phi-3 Mini chatbot to HF Space. Designed to serve as both a usable chat UI and a machine-readable API for automated benchmarking.
- **Impact:** This commit defines the entire foundation. Every subsequent commit is an incremental patch to this file. The phase-config pattern (`PHASE = "Phase 1: Baseline"`) established the convention used across all later phases.

---

### 3. Gradio 5 Migration + History Format Adapter
- **Commit:** `a0f9e43`
- **Date:** 2026-02-16 13:19 UTC
- **Author:** Malhotra (HF)
- **Lines added/removed:** +15 / 2
- **What changed:** `README.md` was updated to bump `sdk_version` from `4.44.1` to `5.9.1` and set `python_version: 3.11`. `app.py` gained a history-format conversion block inside `chat()` to handle Gradio 5's breaking change from tuple-based history to dict-based (`{"role": ..., "content": ...}`) history objects.
- **Why:** Gradio 5 changed the format of the `history` argument passed to chat functions, breaking the original code within 7 minutes of first deployment.
- **Impact:** A necessary compatibility fix. Without this, all chat history would be lost after the first message. This was the first time a real runtime behavior difference forced a code change.

---

### 4. `parse_history()` Extraction + API Error Hardening
- **Commit:** `b8c8932`
- **Date:** 2026-02-16 13:34 UTC
- **Author:** Malhotra (HF)
- **Lines added/removed:** +55 / 32
- **What changed:** The inline history-conversion logic was extracted into a dedicated `parse_history()` function that robustly handles both dict-format and tuple/list-format history items. The `api_chat()` function was wrapped in `try/except` with structured error returns. The API tab UI was updated to document the Gradio 5 SSE endpoint format (`/gradio_api/call/api_chat`) and the `history_input` field was hidden.
- **Why:** The inline conversion in `chat()` was fragile and duplicated. The API endpoint had no error handling, which would make benchmark failures opaque.
- **Impact:** The largest single refactor in the HF Space history (55 add / 32 remove). Materially improved reliability and debuggability for the benchmark harness.

---

### 5. ZeroGPU Support — `@spaces.GPU` Decorator
- **Commit:** `277270b`
- **Date:** 2026-02-17 05:38 UTC
- **Author:** Malhotra (HF)
- **Lines added/removed:** +10 / 2
- **What changed:** Added `import spaces` at the top of `app.py`. Added the `@spaces.GPU` decorator to `generate_response()`. Added `model.to("cuda")` as the first line inside the decorated function. Changed `input_ids.to(model.device)` to `input_ids.to("cuda")`. Added `"hardware": "zero-a10g"` to `MODEL_CONFIG`. Changed the `PHASE` label from `"Phase 1: Baseline"` to `"Phase 1: Baseline (ZeroGPU)"`.
- **Why:** ZeroGPU allocates GPU resources only within functions decorated with `@spaces.GPU`. Without the decorator, the model runs on CPU (or fails). The `model.to("cuda")` call inside the function is required because the GPU is not available at module load time.
- **Impact:** This is the single most functionally critical commit. Without it, all inference runs on CPU and the benchmark results are meaningless (ZeroGPU A10G throughput is the entire experimental target). This commit is what makes the app actually work as intended.

---

## Rewrite History

There are no full rewrites. The `app.py` evolved through incremental patches on a single file from its creation. The largest single change (commit `b8c8932`) refactored ~87 lines of the file but retained the overall architecture.

The `master` branch commit (`e9d28ae`) is a completely different codebase (React/JavaScript) with no relation to the `hf/main` branch Python work.

---

## Reversions

No commits in this repository revert a prior commit. All changes moved forward. The closest to a reversion was the Gradio 4→5 SDK bump in `a0f9e43`, which immediately invalidated the history-handling code written in `7e766ad` — but this was addressed via a forward fix rather than a rollback.

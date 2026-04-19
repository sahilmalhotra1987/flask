# Narrative: Why This Code Exists and How It Evolved

## Background

This repository is a personal machine-learning research and learning project by Sahil Malhotra (sahil.x.malhotra@gmail.com). It exists as a multi-project workspace hosted locally, but its primary engineering content is a Hugging Face Space called **SahilRS/phi3-mini-chat** — a Gradio-based chatbot and benchmarking harness built around Microsoft's Phi-3 Mini 4k Instruct model. The overarching goal was to learn, measure, and systematically improve LLM inference performance on ZeroGPU (A10G) hardware provided by Hugging Face's PRO tier.

The project was created as a structured multi-phase experiment: start with a plain FP16 baseline, then explore quantization (INT8, INT4), attention optimizations (SDPA, FlashAttention), and generation-strategy tuning (greedy decoding, static KV cache). Every phase's result was benchmarked, and findings were recorded in a companion benchmark dashboard. The codebase is therefore less of a product and more of a living lab notebook — each commit represents a deliberate experiment with a hypothesis.

## The Detached Commit

The oldest commit in the repo (March 12, 2025 — nearly a year before the HF Space work began) is an unrelated, orphan-style change: a 577-line React/styled-components homepage component for a project called "techjockey" (a software marketplace clone), committed directly to `master` from the author's local machine. This commit is on a completely separate branch lineage from the HF Space work, which lives on `remotes/hf/main`. The two histories were never merged; the master branch contains only this single React commit while the entire HF Space development lives in `hf/main`.

## The Hugging Face Space Evolution (February 16–17, 2026)

All eleven HF Space commits were pushed within a 17-hour window on February 16–17, 2026. The initial commit bootstrapped the Hugging Face Space scaffold (`.gitattributes` for Git LFS, a `README.md` with the Gradio card metadata). Within minutes, the first `app.py` was uploaded: a clean ~116-line Gradio app with a two-tab UI (Chat and API) that loaded Phi-3 Mini in FP16, exposed a JSON API endpoint for benchmark scripts, and emitted per-inference timing metrics. The phase label `"Phase 1: Baseline"` was baked into the config dict, signalling that this was the first of many planned experiments.

The next hour saw rapid iteration: the Gradio SDK version was bumped from 4.44.1 to 5.9.1 (a breaking change requiring history-format rewrites), a `parse_history()` helper was extracted to handle the new dict-based message format, the API endpoint gained structured error handling with full tracebacks, and the UI was simplified. The final commit the following morning added the `import spaces` and `@spaces.GPU` decorator — the key fix that makes the function eligible for ZeroGPU GPU allocation — and hardcoded `model.to("cuda")` inside the GPU-decorated function, along with a `hardware: "zero-a10g"` config field. This commit represents the repo reaching a functional deployed state.

## Current State

The repository, as of its most recent activity, is a working Phase 1 baseline chatbot deployed on Hugging Face ZeroGPU. The architecture is intentionally simple: single `app.py`, no backend database, no authentication layer, no CI/CD pipeline. It is maintained by one person as a learning project. Based on the memory notes accompanying this codebase, six more phases of optimization were planned and completed on the HF Space itself (the files for those phases — `app_phase2.py` through `app_phase6.py` — are stored in the local project directory, not in this git history). The `master` branch with the unrelated React component has never been updated since March 2025.

---

## Timeline

| Date | Event | Commit |
|---|---|---|
| 2025-03-12 | Techjockey React homepage component committed to `master` from local machine | `e9d28ae` |
| 2026-02-16 13:12 UTC | HF Space initialized: `.gitattributes` + README scaffold | `7fb452e` |
| 2026-02-16 13:12 UTC | First `app.py` uploaded: Phase 1 baseline chatbot (Gradio 4.x, no ZeroGPU) | `7e766ad` |
| 2026-02-16 13:12 UTC | `requirements.txt` uploaded (`transformers`, `torch`, `accelerate`) | `208ce41` |
| 2026-02-16 13:13 UTC | README updated with Gradio card metadata | `a9cbe66` |
| 2026-02-16 13:13 UTC | `requirements.txt` trimmed | `d2a3cf7` |
| 2026-02-16 13:13 UTC | README emoji/color updated | `86eaec3` |
| 2026-02-16 13:19 UTC | Gradio upgraded to 5.9.1; history format adapter added to `chat()` | `a0f9e43` |
| 2026-02-16 13:34 UTC | `parse_history()` helper extracted; API endpoint hardened with try/except | `b8c8932` |
| 2026-02-16 13:44 UTC | Minor patch (5 lines) | `8044a91` |
| 2026-02-16 13:48 UTC | Patch (8 in / 4 out) | `0428767` |
| 2026-02-17 05:38 UTC | `import spaces` + `@spaces.GPU` decorator added; ZeroGPU support finalized | `277270b` |

---

## Open Questions from Commit History

- The `master` branch contains a React homepage (`techjockey/Home.js`) that was never followed up on. Was the techjockey project abandoned, or does it live elsewhere?
- Phase 1 is the only phase committed to the HF Space git history. The memory notes describe phases 2–6 with dramatically different performance results. Where are the `app_phase2.py`…`app_phase6.py` files deployed from? Are they pushed to a different HF Space repo?
- The `requirements.txt` contains only 3 packages (`transformers`, `torch`, `accelerate`). Later phases use `bitsandbytes` for quantization and `spaces` for ZeroGPU — were those added to requirements for those phases or are they pre-installed in the HF Space environment?
- Commit messages from the HF Space (`"Upload app.py with huggingface_hub"`) carry no phase or intent metadata. This makes it impossible to distinguish what problem each commit was solving without reading the diff. Was there a decision not to write descriptive commit messages for the HF Space workflow?

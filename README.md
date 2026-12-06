# Triage Hounds

**Automate the triage. Verify the automation. Audit the agent.**  
診断を自動化し、その自動化自体を検証する。

A personal lab by **Haruna Nishiwaki**（西脇 はるな）, a QA / security engineer and Registered Information Security Specialist（情報処理安全確保支援士）.

In an era when scanners and AI agents do the work, this lab builds working tools and evaluation data around a practical question: how do we trust an automated judgment, how do we verify it, and how do we investigate when something goes wrong?

This is a designed lab, not a shipped product. As of 6 December 2026 (Asia/Tokyo), the evaluation code, demo, and measured reports are not public yet. This README does not invent them.

## The three works

One lab, one story — not three disconnected demos.

1. **LLM triage evaluation pipeline for vulnerability findings** (the calling card)  
   Design complete. PoC experiment design is ready. Execution is waiting on external API key setup.  
   Nuclei / ZAP findings are normalized, an LLM proposes action / likely false positive / insufficient information (return to a human), and results are scored against human labels. The primary metric is **critical miss rate** (serious true positives treated as false positives) — not agreement rate. Playwright reproduction is a **v2 roadmap** item, not a v1 feature.

2. **Forensic / IR audit tool for AI agents** (the flagship)  
   Concept and design direction decided. To be built on the foundation of Work 1.  
   The runtime records what the model requested separately from what actually executed, and is designed to show what tool history alone cannot prove — including log gaps presented as unknowns. Red-teaming regression tests are an **extension of this work**, not a separate product.

3. **Rule-change impact analysis with Z3** (small and time-boxed)  
   Concept decided. Will be kept small and time-boxed.  
   A general tool for finding counterexamples when rules change. It may be illustrated with a fictional, bounded scoring-and-exception ruleset. It is not a caregiving-product demo.

## Evaluation philosophy

A high agreement rate with human labels can hide a dangerous policy. This lab also measures:

- Critical miss rate (primary)
- Per-class precision, recall, and confusion matrices
- The rate of “insufficient information” returns to a human, and accuracy on cases that were not returned
- Judgment instability (run-to-run variance)
- Cost and the effect on human review time

Claims such as “tamper-proof” or “exhaustive” will be written only with the conditions under which they hold. Failure cases will be published alongside successes. Experiments use harmless canaries on a self-owned lab only.

## Planned stack

Python, JSON / JSONL, SQLite, Nuclei, ZAP, Playwright (Work 1 v2 and the Work 2 extension), and Z3. Model comparison is designed around Sakura AI Engine preview models (`GLM-5.3-Flash`, `DeepSeek-V4.1-Flash-1017`) and Gemini for a small set of harder cases. The plan is to include Grok as one of the models compared in the Work 1 triage evaluation.

## Links

- X: [x.com/nhnmomonga](https://x.com/nhnmomonga)
- LinkedIn: [haruna-nishiwaki-70088233](https://www.linkedin.com/in/haruna-nishiwaki-70088233)
- GitHub profile: [github.com/nhnmomonga](https://github.com/nhnmomonga)

The evaluation code for the three works is not public yet.

## This landing page

`index.html` is a single self-contained page (inline CSS, no build step) prepared as a work link for a *Grok for Builders* application. It is written in English and Japanese.

- English is the default.
- Use the **EN / 日本語** toggle in the header, or open the page with `?lang=ja` (or `?lang=en`).
- The chosen language is remembered in `localStorage`.
- The HTML `lang` attribute follows the active language.

The evaluation code, demo, and measured reports for the three works are not public yet.

Do not treat the preview PNG files as part of the published site.

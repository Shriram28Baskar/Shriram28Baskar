<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/header-light.svg" />
  <img src="assets/header-dark.svg" alt="Shriram Baskaran — Applied AI Engineer" width="100%" />
</picture>

I build Applied AI systems with **hard verification and security boundaries**—so coding agents can't silently weaken tests, browser agents can't be hijacked by untrusted web pages, and user-facing LLM apps ground every claim in verifiable evidence.

**Live Apps:** [PROVECODE](https://provecode.vercel.app) · [BriefReady](https://brief-ready-smoky.vercel.app) ([Eval Evidence](https://brief-ready-smoky.vercel.app/evidence)) · [Scam Second Opinion](https://scam-second-opinion-two.vercel.app)

---

### Selected Work

| Project | What It Does | Verified Proof & Stack | Links |
|---|---|---|---|
| **PROVECODE** | Catches AI coding agents quietly weakening tests (count-preserving assertion downgrades, skipped checks, narrowed CI) | **97%** (`36/37`) count-preserving recall vs. **19%** baseline (`p = 3.7e-09`) · CLI, GH Action, pre-commit · Python, `pytest` | [Repo](https://github.com/Shriram28Baskar/provecode) · [Demo](https://provecode.vercel.app) |
| **BriefReady** | Converts messy WhatsApp/audio client messages into grounded project briefs without inventing requirements | **100%** quote fidelity · prompt-injection filter · AI → rules fallback · **817** unit + **175** E2E tests · Next.js 16, Vercel AI SDK, Gemini, Zod | [Repo](https://github.com/Shriram28Baskar/Brief_Ready) · [App](https://brief-ready-smoky.vercel.app) |
| **Scam Second Opinion** | WhatsApp, Telegram & Web scam checker in English, Hindi & Tamil backed by SEBI/RBI lists, Safe Browsing & domain age | **404-item** multimodal eval suite · guardian alerts & golden-hour flow · TypeScript, Next.js, Supabase, Gemini, `PGlite` | [Repo](https://github.com/Shriram28Baskar/Scam_Second_Opinion) · [App](https://scam-second-opinion-two.vercel.app) |
| **Proxy AI** *(Active)* | Voice-first Indian-language citizen portal agent using CaMeL-inspired Dual-LLM isolation & Agent Intent Firewall (`aif`) | **443+** passing tests (`M0–M1b`) · sandboxed FastAPI/HTMX clones · `browser_policy.py` · Python, Playwright, LiteLLM | [Repo](https://github.com/Shriram28Baskar/Proxy_AI) |
| **PromptAegis** | Deterministic post-generation tool governance gateway for autonomous AI agents (`RBAC` · policy rules · risk gating) | Priority interception pipeline + payload normalization + forensic audit trace · Python, FastAPI, React, Docker | [Repo](https://github.com/Shriram28Baskar/PromptAegis_RI) |
| **StudyBuddy** | Full-stack RAG study platform with adaptive weekly roadmaps driven by MCQ scores and burnout analytics | Pytest + Vitest CI/CD · semantic document chat · FastAPI, React 18, Vite, Firebase, Docker | [Repo](https://github.com/Shriram28Baskar/StudyBuddy) |
| **Route Resilience** | Urban road network criticality and cascading-failure analysis for **ISRO NNRMS PS4** | Invariant-tested resilience index & ablation modeling · Python, FastAPI, Next.js, Docker | [Repo](https://github.com/Shriram28Baskar/route-resilience) |

---

### Engineering Highlights

**1. Catching Silent Test Weakening (`PROVECODE`)** — When an AI agent weakens an assertion without reducing assertion count, naive linters pass it. PROVECODE ties each test to its approved contract condition:

```diff
  # tests/test_pricing.py — assertion count unchanged (1 -> 1)
- assert apply_discount(100, 0.50) == 80.00
+ assert apply_discount(100, 0.50) >= 0
  # PROVECODE: S2 BLOCKING — equality replaced by trivial bound on contract C1 (20% cap)
```

**2. Architectural Prompt-Injection Defense (`Proxy AI`)** — Untrusted webpage content never enters the planner's context, and irreversible actions require both firewall approval and spoken confirmation:

```mermaid
flowchart LR
    U[Voice / IntentContract] --> P[Privileged Planner<br/>No raw page text]
    P --> E[Executor]
    E <--> F[Agent Intent Firewall<br/>Allow / Confirm / Block]
    E --> X[Quarantined Extractor<br/>Schema-only · No tools]
```

<details>
<summary><strong>Live UI Screenshots — BriefReady (Input Extraction &amp; Prompt-Injection Rejection)</strong></summary>
<br/>

| Messy Input → Grounded Brief | Trust Panel & Injection Defense |
| :---: | :---: |
| ![BriefReady paste screen](https://raw.githubusercontent.com/Shriram28Baskar/Brief_Ready/main/docs/images/paste-screen.png) | ![BriefReady trust panel](https://raw.githubusercontent.com/Shriram28Baskar/Brief_Ready/main/docs/images/trust-panel.png) |

</details>

---

### Technical Stack & Other Work

- **AI & Agents:** Dual-LLM / CaMeL Isolation · Tool Gateways · RAG · Structured Outputs (`Pydantic v2`, `Zod`) · `LiteLLM` · `Vercel AI SDK` · `Gemini`
- **Engineering & Verification:** `Python 3.11+` · `FastAPI` · `TypeScript` · `Next.js` · `React` · `Playwright` · `pytest` · `Vitest` · `SQLite` · `Supabase` · `Docker` · `GitHub Actions`
- **More Repositories:** [Adversary-in-the-loop](https://github.com/Shriram28Baskar/Adversary-in-the-loop) *(MITRE ATT&CK agent eval architecture)* · [PromptGuard](https://github.com/Shriram28Baskar/PromptGuard) *(injection detection gateway)* · [EaglesEye-AI](https://github.com/Shriram28Baskar/EaglesEye-AI) *(clinical alerting prototype)* · [All 19 Repositories](https://github.com/Shriram28Baskar?tab=repositories)

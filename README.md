<div align="center">

<img src="assets/hero-banner.svg" alt="Shriram Baskaran — Applied AI Engineer" width="100%" />

<br/>

<img src="assets/proof-strip.svg" alt="Verified Engineering Metrics" width="100%" />

<p>
  <strong>Live Deployments:</strong>
  <a href="https://provecode.vercel.app"><strong>PROVECODE</strong></a> &nbsp;·&nbsp;
  <a href="https://brief-ready-smoky.vercel.app"><strong>BriefReady</strong></a>
  (<a href="https://brief-ready-smoky.vercel.app/evidence">Eval Evidence</a>) &nbsp;·&nbsp;
  <a href="https://scam-second-opinion-two.vercel.app"><strong>Scam Second Opinion</strong></a>
</p>

</div>

---

### Applied AI Thesis

> **Most AI prototypes fail at the boundaries—when untrusted inputs hijack tool calls, models silently loosen their own checks, or outputs aren't grounded in verifiable evidence.**
> I engineer Applied AI systems around **architectural isolation, deterministic guardrails, and reproducible evaluations**.

<div align="center">
<img src="assets/systems-map.svg" alt="Applied AI Systems Portfolio Map" width="100%" />
</div>

---

### Flagship Systems

#### 1. [PROVECODE](https://github.com/Shriram28Baskar/provecode) · [Live Demo](https://provecode.vercel.app)
**Catches AI coding agents that quietly weaken tests to make broken changes pass.**
- **The Problem:** When an agent edits both code and tests, assertion-counting tools miss count-preserving downgrades (e.g., replacing `== 80.00` with `>= 0`).
- **What I Built:** Contract-linked test-integrity verification delivered as a Python CLI, GitHub Action, and pre-commit hook (`pytest`/`unittest`), paired with [provecode-action-demo](https://github.com/Shriram28Baskar/provecode-action-demo).
- **Verified Proof:** Caught **36/37 (97%)** count-preserving weakenings vs. **7/37 (19%)** for the count-based baseline on the Tier A held-out split (`p = 3.7e-09`), with **0/6** legitimate edits blocked.

#### 2. [BriefReady](https://github.com/Shriram28Baskar/Brief_Ready) · [Live App](https://brief-ready-smoky.vercel.app) · [Evidence](https://brief-ready-smoky.vercel.app/evidence)
**Turns messy client chats into verified project briefs—without inventing a single requirement.**
- **The Problem:** Standard LLM summarizers hallucinate scope details or fall for prompt injections embedded in client messages.
- **What I Built:** End-to-end scope extraction, gap-questioning, client sign-off, and change-request tracking (`Next.js 16`, `React 19`, `TypeScript`, `Vercel AI SDK 7`, `Gemini`, `Zod`) with an AI-to-rules fallback.
- **Verified Proof:** **100% quote fidelity** across evaluation runs, prompt-injection rejection panel, **817 unit tests** + **175 Playwright E2E tests** (desktop & mobile, WCAG 2.2 AA / Lighthouse Accessibility 100).

#### 3. [Scam Second Opinion](https://github.com/Shriram28Baskar/Scam_Second_Opinion) · [Web Checker](https://scam-second-opinion-two.vercel.app)
**WhatsApp-first, multilingual scam verification for Indian families (English, Hindi & Tamil).**
- **The Problem:** Elderly and non-English-first users get targeted by fake investment groups, malicious APKs, and phishing links with no fast way to verify claims.
- **What I Built:** Multimodal message/screenshot/link/voice-note checker (`Next.js`, `TypeScript`, `Supabase`, `Gemini`, Telegram & WhatsApp Cloud APIs) that grounds verdicts in SEBI/RBI registries, domain age, Google Safe Browsing, and automated guardian alerts.
- **Verified Proof:** Benchmarked via a reproducible **404-item multimodal evaluation harness** (`Vitest`, `PGlite` DB tests, `Playwright + axe` E2E).

#### 4. [Proxy AI](https://github.com/Shriram28Baskar/Proxy_AI) *(Active Build — M0–M1b Complete, M2 In Progress)*
**Voice-driven citizen portal agent with CaMeL-inspired Dual-LLM security and spoken consent.**
- **The Problem:** General browser agents are slow, brittle on government portals, and vulnerable to indirect prompt injection on the pages they read.
- **What I Built:** A skills-first Playwright executor paired with a **Privileged Planner** (never sees raw page text), a **Quarantined Extractor** (schema-constrained, toolless), and a standalone **Agent Intent Firewall (`aif`)** enforcing domain allowlists, provenance checks, and spoken confirmation on irreversible actions.
- **Verified Progress:** **443+ passing tests** across LLM provider routing/caching (`LiteLLM`), sandboxed portal clones (`FastAPI`, `HTMX`, `SQLite`), UI-drift simulation, and default-deny Chromium browser policies.

#### 5. [PromptAegis](https://github.com/Shriram28Baskar/PromptAegis_RI)
**Deterministic post-generation tool governance gateway for autonomous AI agents.**
- **What I Built:** Runtime interception layer (`FastAPI`, `React 18`, `Docker`) enforcing `RATE_LIMIT -> POLICY_DENY -> RBAC_DENY -> RISK_GATE -> ALLOW`, pre-execution payload normalization against obfuscated attacks, and cryptographic forensic audit logs.

#### 6. [StudyBuddy](https://github.com/Shriram28Baskar/StudyBuddy) · [Route Resilience](https://github.com/Shriram28Baskar/route-resilience)
- **StudyBuddy:** Full-stack RAG study assistant with adaptive MCQ-driven roadmap regeneration, burnout risk analytics, real-time collaboration, and CI/CD (`FastAPI`, `React 18`, `Firebase`, `Docker`).
- **Route Resilience:** Urban road network graph-theoretic criticality and cascading-failure analysis built for **ISRO NNRMS PS4** (`FastAPI`, `Next.js`, `Docker`, invariant test suite).

---

### Core Engineering Stack

| Area | Technologies & Practices |
|---|---|
| **Agent Architecture & Safety** | Dual-LLM / CaMeL Isolation · Tool Gateways · RBAC & Policy Rules · Prompt-Injection Defense · Provenance Tracking |
| **LLMs, RAG & Multimodal** | Gemini · LiteLLM · Vercel AI SDK · Structured Outputs (`Pydantic v2`, `Zod`) · RAG Pipelines · Speech / Multimodal Flows |
| **Evaluation & Verification** | `pytest` · `Vitest` · `Playwright` · `PGlite` · Adversarial Corpora · Reproducible Benchmark Harnesses · `GitHub Actions CI` |
| **Backend, Data & Frontend** | `Python 3.11+` · `FastAPI` · `TypeScript` · `Next.js` · `React` · `SQLite` · `Supabase / PostgreSQL` · `Docker` |

---

<div align="center">
  <strong>Open to Applied AI Engineering roles & collaborations</strong><br/>
  <a href="https://github.com/Shriram28Baskar?tab=repositories">Explore All Repositories</a>
</div>

# Scheme Finder

**Tell us about yourself in a chat. We tell you which government schemes you qualify for, why, what documents you need, and how to apply.**

---

## 1. The problem

India has thousands of central and state government schemes: scholarships, farmer support, health insurance, pensions, housing, maternity benefits, skill training. A huge amount of this money goes unclaimed every year. Not because people don't qualify, but because:

- They don't know the scheme exists.
- Eligibility rules are buried in long, confusing PDFs and portals.
- Information is mostly in English, while the people who need it most speak Hindi, Gujarati, Marathi, etc.
- Rules differ by state, age, income, caste category, gender, occupation, and more.
- Rules change, and old information circulates.
- Middlemen charge money for what should be free guidance.

## 2. The solution

Scheme Finder is a chat-based assistant (Telegram first, WhatsApp later, with a simple web form) that:

1. Asks a few simple questions about the user.
2. Instantly returns the schemes they are **eligible for**, **maybe eligible for**, or **not eligible for**, with the exact reason for each.
3. Explains each scheme in plain language: benefit, documents required, where and how to apply, with a link to the official source.
4. Answers follow-up questions ("What if I don't have an income certificate?") using only official scheme documents, with citations.
5. Works in English and Hindi (more languages later).

## 3. Who it is for

- Individuals and families looking for benefits they may be missing.
- Students looking for scholarships.
- Farmers, small shop owners, daily-wage workers, senior citizens, women, and persons with disabilities.
- NGOs and volunteers who help others (family mode, planned).

## 4. Key design principle

> **The rules engine decides eligibility. The LLM never does.**

Language models can hallucinate. Telling someone they qualify (or don't) for a benefit is a high-stakes decision, so:

- **Eligibility** is evaluated by a deterministic rules engine over structured, human-reviewed rules.
- **LLMs are used only** (a) offline, to extract draft rules from scheme documents, which a human reviews, and (b) online, to explain schemes and answer questions, grounded in retrieved official text with citations.
- If the system doesn't know, it says so instead of guessing.

## 5. Features

### MVP
| # | Feature | Description |
|---|---|---|
| 1 | Guided profile intake | 6-8 simple questions: state, age, gender, income, occupation, category, family size |
| 2 | Eligibility engine | Eligible / Maybe / Not eligible, with reasons |
| 3 | Scheme detail | Benefit, documents, how to apply, source link, last-verified date |
| 4 | Follow-up Q&A (RAG) | Cited answers grounded in official documents |
| 5 | Multilingual | English + Hindi |
| 6 | Telegram bot | Main user interface |

### Data and pipeline
| # | Feature | Description |
|---|---|---|
| 7 | Ingestion pipeline | Scrape/parse official pages and PDFs, extract structured rules |
| 8 | Admin review UI | Low-confidence extractions flagged for human approval |
| 9 | Freshness tracking | Re-check sources, flag changed pages, show last-verified date |
| 10 | Eval harness | 50-100 hand-checked profiles, accuracy tracked per release, CI fails on regression |

### Planned (v2)
Document checklist, life-event triggers (new baby, job loss), deadline reminders, family mode, voice input, WhatsApp, anonymous analytics dashboard.

## 6. How it works

```
Official sources (portals, state sites, PDFs)
        |  scraper workers
   raw_documents
        |  LLM extraction -> structured JSON (Pydantic-validated)
   scheme_drafts --> human review UI (low-confidence flagged)
        |  approved
   schemes + eligibility_rules + chunks (embeddings)

User (Telegram / Web) -> profile intake
        |
   Rules engine (deterministic) -> eligible / maybe / not eligible + reasons
        |
   RAG layer -> plain-language explanation + citations
```

## 7. Tech stack

| Layer | Choice |
|---|---|
| API | Python, FastAPI, Pydantic v2 |
| Database | PostgreSQL + pgvector |
| ORM / migrations | SQLAlchemy 2.0 (async), Alembic |
| Background jobs | ARQ or Celery + Redis |
| LLM | Gemini Flash (extraction, explanations) |
| Embeddings | multilingual-e5 or bge-m3 |
| Scraping / parsing | httpx, BeautifulSoup, PyMuPDF |
| Bot | python-telegram-bot |
| Admin UI | Next.js |
| Infra | Docker Compose, GitHub Actions, Railway/Fly.io |
| Observability | structlog, Langfuse / OpenTelemetry |

## 8. Data model (core tables)

- `schemes`: name, level (central/state), state, category, benefit, source_url, last_verified_at
- `eligibility_rules`: scheme_id, rule JSON (e.g. `{"all": [{"field": "age", "op": ">=", "value": 60}]}`)
- `scheme_chunks`: scheme_id, text, embedding, language
- `user_profiles`: minimal, consent-based, deletable
- `eval_cases`: profile + expected schemes (accuracy benchmark)

## 9. Privacy and safety

- Collect only what eligibility needs, with explicit consent.
- `/deleteme` command removes all user data.
- No personal data in logs.
- Clear disclaimer: results are guidance, not a guarantee; always confirm on the official portal.
- Every answer shows its source and last-verified date.

## 10. How success is measured

- **Rules engine accuracy** on the eval set (target: 95%+), compared against an LLM-only baseline.
- **Extraction accuracy** of LLM-drafted rules vs. hand-written ground truth.
- **Answer groundedness:** percentage of answers with valid citations.
- **Latency:** match results in under 500 ms.
- Real-user feedback from a small pilot (friends, family, local NGOs).

## 11. Scope (v1)

- Central schemes + Gujarat + Maharashtra
- English + Hindi
- Telegram first
- ~30 hand-written schemes to start, then ingestion pipeline to scale

## 12. Build plan

| Week | Focus |
|---|---|
| 1 | Hand-write rules for 30-50 schemes, build rules engine, API, eval harness |
| 2 | Ingestion pipeline, review UI, measure LLM extraction accuracy |
| 3 | RAG explanations with citations, Telegram bot, multilingual, deploy, docs |

## 13. Why this project matters

- Solves a real, measurable problem for real people.
- Shows a deliberate architecture decision (rules engine + RAG) instead of "just ask the LLM".
- Demonstrates backend depth: pipelines, workers, vector search, evaluation, privacy, observability.
- Produces concrete numbers (accuracy, latency) and a live demo.

## 14. Disclaimer

Scheme Finder is an informational tool and is not affiliated with any government body. Always verify eligibility and application details on the official portal.
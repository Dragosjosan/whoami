# `>whoami_`

- Inspired by the linux terminal command `whoami`, this application maps a name (first last, first or last) to a country, sex and distribution after year popularity

# Users and intended audience

Users who want to:
- avoid mistakes in Emails by switching the last with first name
- know more about person they are comunicating with
- are curious about a name's origin

# Product requirement

- It takes a name (any combination of first and last) and outputs probabilitties: first/last, country of origin, sex, and age distribution.
- It allows up to 4 space-separated tokens (keeping hyphenated names like `Marc-Anthony` as 1 token, so names like `Marc-Anthony Smith`, `Jean-Luc Van Der Berg`, or `Juan Carlos García Márquez` work).
- If it's not a real name, it rejects it.
- I shows the name on a virtal abstracted globe

# Technical implementation

- Fronted in React Typescript 
- FastAPI Backend 
- SQLite database. Make sure you take into consideration that the app works in a container, and we need a stable mount not ephemeral.
- Type one model/ decision mode: either Jev from TypeSafe.ai or Google's decision model 2.


# Design

- It's a mobile first website. All functionality is expected to also work on mobile.
- The focus is to solve the user's problem: what is the given name, family name, country of origin, etc
- A combination between mock 1 and mock 3 from @mocks/
- It should follow the design principle KISS (keep it simple stupid) like in Steve Krug's "Don't make me think"
- The design system from @josanai-design is followed

# Deployment

- On linux VPS using Cloudflare, host Nginx, and Docker Compose (frontend bound to `127.0.0.1:3003` behind host Nginx)

# User flow

- The user enters a name > a validation takes place 
- The model is called
- Result is displayed
- User is informed that this is a prediction, and might be wrong

## Validation
- We need input validation, not name validation
- Allows up to 4 space-separated tokens (hyphens and apostrophes like `Marc-Anthony` or `O'Connor` stay inside a token), rejects digits and special characters (e.g. $, %, ^, etc)
- Alows names with accent (e.g. french, etc) so not only ASCII but UTF-8 

# Marketing

- Use the `>whoami_` terminal wordmark with a teal prompt and cursor.
- We need an animation for the marketing stunt. Similar to the meme where one has to push the red button with two bad choices, and we help.

# AI Instructions

## Work Process
- We follow a step by step approach, where I can exercise Dilligence (check logic, implementation, design, etc)

## Code implementation

- Python code with types (pydantic) and checks through ruff, ty
- No comments are used when generating code, with the exception of regex expressions, or settings where it helps us in the future understand. Keep comments as low as possible.
- All function names are easy to understand, as made for lay people
- LLM API: swappable Type-1 decision models behind an abstract base class (`ABC`), using official SDKs (`typesafe-sdk` for Jev, `google-genai` for Gemini Decision 2) plus a local mock provider for dev/tests.
- No raw SQL in the repository — always use an ORM library (SQLAlchemy 2.0).

## Implementation Phases

- **Phase 1 — Backend core & project foundation:** layered FastAPI backend (`routers/`, `services/`, `repositories/`, `models/`, `schemas/`, `data/`), `Makefile` (`build`, `run`, `stop`, `install`, `check`, `lint`, `typecheck`, `test`), UTF-8 input validation & NFC normalization, SQLAlchemy SQLite 30-day cache, `ABC` swappable decision model providers (`typesafe-sdk`, `google-genai`, `mock`), FastAPI endpoints, and unit/API tests.
- **Phase 2 — Mobile-first React + TypeScript frontend:** UI based on `mock-4-combined.html` and `@josanai-design`, interactive globe, greeting card, origin list, sex/commonality/decade insights, connected to the FastAPI backend.
- **Phase 3 — Deployment & open-source polish:** `Dockerfile`s, `docker-compose.yml` with persistent SQLite mount, Nginx config & VPS rate-limiting guide, `draw.io` architecture diagram, `LICENSE`, and polished `README.md`.

## Agreed Model `request_payload`

Both TypeSafe.ai Jev and Google Gemini Decision 2 evaluate atomic System-1 snap judgments (`noul`, `choice` up to 255 options, `score`) in one parallel pass with zero generated text tokens. To eliminate left-to-right positional bias (e.g. reversed email/directory names like `"Iacob Diana"`), multi-token inputs are passed in a **position-neutral sorted state** (`"Unordered words from a personal name candidate: Diana, Iacob"`). Each lookup builds a provider-agnostic payload containing:
1. `is_real_name` (`noul` with explicit `true`/`false` boundary criteria) — rejects non-names below `min_name_probability` (rejected results are cached too).
2. Given / family split — for 1 token, `token_0_role` (`choice`: `given_name` vs `family_name`); for 2–4 tokens, `best_first_last` (`choice` comparing each valid contiguous `First-Name + Family-Surname` pair against the position-neutral state).
3. `country_of_origin` (`choice`) — 195 ISO-3166-1 country codes; backend enriches the top countries with static `(name, lat, lon)` coordinates from `backend/src/data/countries.py`.
4. Per-token `token_i_sex` (`choice`: `male`, `female`) — evaluated per token in parallel so Python reads ONLY the identified given name's sex (returns `null` for surname-only inputs).
5. Per-token `token_i_birth_decade` (`score`: 8 ordered decade anchors from `1950s` to `2020s`) — evaluated per token in parallel so Python reads ONLY the identified given name's birth-decade distribution (empty for surname-only inputs).
6. `commonality` (`score`: 4 concrete rubric anchors from Rare to Very common) — maps to the 1–4 commonality tier.

## Repository Structure

```text
whoami/
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── src/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── routers/
│   │   ├── services/
│   │   │   └── providers/
│   │   ├── repositories/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── data/
│   └── tests/
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── index.html
│   └── src/
│       ├── main.tsx
│       ├── App.tsx
│       ├── api/
│       ├── hooks/
│       ├── utils/
│       ├── components/
│       │   └── ui/
│       ├── styles/
│       └── types/
├── deploy/
├── docs/
├── data/
├── josanai-design/
├── docker-compose.yml
├── Makefile
├── .env.example
├── .gitignore
├── LICENSE
├── PLAN.md
└── README.md
```

## Project structure

- A Makefile is created to run commands such as docker build, etc
- Modular code, modules/files are small and are categorized per functionality.
- Is open source, so it needs to look professional. Not complicated, but professional
- README build just like this plan.
- A draw.io diagram is available for the architecture (even though it's simple)

## Database (sqlite)

- Each searched name is saved in the sqlite db, which acts like caching: we first check if the name was already searched for with the **currently active model** and present the result if it is not older than 30 days.
- **Input normalization:** before looking up or saving, inputs are normalized (`normalized_input`: trimmed, lowercased, collapsed whitespace, Unicode NFC) so `"  Marc-Anthony   Smith "` and `"marc-anthony smith"` hit the same cache entry, while still preserving the original `user_input`.
- **Model-switch cache invalidation:** cache lookup keys on `(normalized_input, llm_model)`. If the active model changes (e.g. saved result was generated by JEV, current active model is Gemini Decision 2), the previous cache entry is treated as invalid/stale, a fresh search is run with the new model, and the new result is saved as a new row with a new `uuid`.
- We have the 30 days limit, because models advance on almost a monthly basis.
- DB schema fields: `uuid`, `user_input` (raw input that passed validation), `normalized_input`, `llm_model` (e.g. JEV or Gemini Decision 2), `request_payload` (what we send to the model, to be discussed), `result` (JSON object), `input_tokens`, `estimated_cost_usd`, `created_at` (UTC timestamp for 30-day TTL), indexed on `(normalized_input, llm_model, created_at)`.


# Rate limiting
- You need to guide me on how to implement rate limiting on our VPS

## Repo design 

- It should look professional
- Each decision you make here, needs to be in this direction: easy to understand and professional

## AI pushback

- Always push back if you think my instruction doesn't move us towards our goal: solve the user problem of not knowing enough about the name and showcasing my AI skills

![image](./branding/whoami-terminal.svg)

<video width="320" height="240" controls>
  <source src="/branding/whoami-feed.mp4" type="video/mp4">
</video>

Built to help people:
- avoid emailing someone by their surname 
- understand who they are writing to
- and explore name origins

Powered by **System-1 decision models** instead of generative LLMs.

---

## Features

- **Safe email greeting suggestion:** recommends a ready-to-copy greeting (`Hi Diana,`) and falls back to the full name or a neutral greeting when confidence is below 80%.
- **Interactive origin globe:** predicts likely countries across 195 ISO-3166-1 countries and plots top matches on an interactive canvas globe with drag, pinch, and zoom controls.
- **More name insights:** sex probability, 4-tier commonality indicator, and 1950s–2020s popularity distribution.
- **Non-name rejection:** rejects objects and non-names (`laptop`, `table`, etc.) and caches rejections to save API credits.
- **Swappable System-1 decision models:** supports **TypeSafe.ai Jev** (`typesafe-sdk`), **Google Gemini Decision 2** (`google-genai`), and an offline **mock** provider behind a shared abstract base class (`DecisionModelProvider`).
- **Model-aware 30-day SQLite cache:** persists results via SQLAlchemy 2.0 ORM keyed on `(normalized_input, llm_model)` with automatic invalidation after 30 days or whenever you switch models.

---

## How the Decision Model Query Works

Instead of asking a generative LLM to stream free-form text and parsing JSON, `>whoami_` uses **non-autoregressive System-1 decision models** (`noul`, `choice`, and `score` primitives) that evaluate all questions in parallel with **zero output tokens**.

1. `is_real_name` (`noul` with explicit true/false boundary criteria) — filters out non-names.
2. `best_first_last` (`choice`) for 2–4 tokens, or `token_0_role` (`choice`) for 1 token — compares valid contiguous given/family splits head-to-head without input-order bias.
3. `country_of_origin` (`choice` over 195 ISO-3166-1 countries) — enriched locally with static `(lat, lon)` coordinates from `backend/src/data/countries.py`.
4. `token_i_sex` (`choice`) and `token_i_birth_decade` (`score`) — evaluated per token in parallel so the backend reads **only** the winning given name's sex and birth-decade distribution.
5. `commonality` (`score` with 4 concrete rubric anchors).

---

## Architecture

See [docs/architecture.drawio](docs/architecture.drawio) for the full architecture diagram (openable in [diagrams.net](https://app.diagrams.net)).

```text
Browser → Cloudflare (TLS + Edge Rate Limit) → VPS Host Nginx (Real-IP + Per-IP/Global Rate Limit)
        → Docker Compose (127.0.0.1:3003)
            ├── frontend (Nginx + React/TS + @josanai-design + Canvas Globe)
            └── backend  (FastAPI → Validation → LookupService)
                           ├── LookupRepository (SQLAlchemy 2.0 → ./data/whoami.db)
                           └── DecisionModelProvider (ABC → Jev | Gemini Decision 2 | Mock)
```

---

## Quick Start

### 1. Clone with the design-system submodule

```sh
git clone --recurse-submodules <repo-url>
cd whoami
cp .env.example .env
```

### 2. Run with Docker Compose

```sh
make build
make run
```

Open [http://localhost:3003](http://localhost:3003). The SQLite database is persisted on the host at `./data/whoami.db`.

Stop the containers with:

```sh
make stop
```

### 3. Local development (without Docker)

Requires Python 3.12+ with [`uv`](https://docs.astral.sh/uv/) and Node.js 22+.

```sh
make install
make run-backend   # FastAPI on http://localhost:8000
make run-frontend  # Vite dev server on http://localhost:5173 (proxies /api -> :8000)
```

---

## Configuration

Copy `.env.example` to `.env` and adjust as needed:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `WHOAMI_LLM_PROVIDER` | `mock` | Active provider: `mock`, `jev`, or `gemini` |
| `WHOAMI_LLM_MODEL` | `mock-decision-1` | Model ID stored in SQLite cache (e.g. `jev-1.16.0` or `gemini-decision-2`) |
| `WHOAMI_TYPESAFE_API_KEY` | *(empty)* | Required when `WHOAMI_LLM_PROVIDER=jev` |
| `WHOAMI_GEMINI_API_KEY` | *(empty)* | Required when `WHOAMI_LLM_PROVIDER=gemini` |
| `WHOAMI_DATABASE_PATH` | `../data/whoami.db` | SQLite file path (overridden to `/app/data/whoami.db` in Docker) |
| `WHOAMI_CACHE_TTL_DAYS` | `30` | Days before a cached lookup expires |
| `WHOAMI_MIN_NAME_PROBABILITY` | `0.5` | Minimum `is_real_name` probability to accept a query |
| `WHOAMI_LOG_LEVEL` | `INFO` | Backend log verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |
| `WHOAMI_PORT` | `3003` | Localhost port exposed by the Docker Compose frontend |

> **Tip:** Always pin a specific model version (such as `jev-1.16.0`) instead of a rolling alias so switching models automatically invalidates previous cache entries.

---

## License

MIT — see [LICENSE](LICENSE).

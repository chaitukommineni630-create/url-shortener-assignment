# Engineering Summary — AI-Assisted URL Shortener Service

> **Assignment:** AI-Proficient Software Engineer — Working Prototype  
> **GitHub Repository:** https://github.com/chaitukommineni630-create/url-shortener-assignment  
> **Mandatory Use Case:** *"Build a scalable URL shortener service with APIs, persistence, and analytics."*

---

## 1. Implementation Approach & Rationale

### Requirement Interpretation
The assignment required building a **production-quality URL shortener** that demonstrates:
- Clear engineering ownership of AI-assisted outputs
- Structured task decomposition
- Validated, testable code

The requirement "scalable URL shortener with APIs, persistence, and analytics" was broken into three concrete engineering tasks:

| # | Task | Component |
|---|------|-----------|
| 1 | Hash-based short ID generation & REST API | `main.py` — FastAPI endpoints |
| 2 | Persistent storage so URLs survive restarts | SQLite via SQLAlchemy ORM |
| 3 | Redis caching layer for high-throughput reads | Redis with 1-hour TTL |
| 4 | Click analytics tracking | `click_count` DB column + `/analytics/{id}` endpoint |
| 5 | Automated test suite (no live dependencies) | `test_main.py` with `fakeredis` |
| 6 | Container packaging for easy local/cloud deployment | `Dockerfile` + `docker-compose.yml` |

### AI Assistance Usage
AI tools (Copilot) were used to:
- Generate boilerplate FastAPI/SQLAlchemy scaffolding
- Suggest the SHA-256 hashing approach for deterministic short IDs
- Propose the cache-aside pattern (check Redis → fall back to DB)
- Draft initial test cases

**Engineering judgment was applied to:**
- Add the missing `click_count` analytics column (not in the AI-generated scaffold)
- Fix the test suite to use `fakeredis` instead of requiring a live Redis server
- Ensure `click_count` is incremented on DB record (not just cached lookups)
- Validate all outputs before acceptance

---

## 2. Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                   Client / Browser                   │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP
┌──────────────────────▼──────────────────────────────┐
│              FastAPI Application (Port 8000)         │
│                                                      │
│  POST /shorten          → Create short URL           │
│  GET  /{short_id}       → Resolve & redirect         │
│  GET  /analytics/{id}   → Click count stats          │
└───────────┬──────────────────────────┬──────────────┘
            │                          │
┌───────────▼──────────┐  ┌────────────▼─────────────┐
│   Redis Cache         │  │   SQLite Database         │
│   (TTL: 1 hour)       │  │   (SQLAlchemy ORM)        │
│   Fast lookup store   │  │   Persistent URL store    │
│                       │  │   + click_count column    │
└───────────────────────┘  └──────────────────────────┘
```

### Key Design Decisions

| Decision | Rationale | Trade-off |
|----------|-----------|-----------|
| **SHA-256 hash (first 7 chars)** | Deterministic — same URL always produces the same short ID; no DB round-trip needed to check for duplicates | Tiny collision probability (~1 in 268 million); acceptable for a prototype |
| **SQLite for persistence** | Zero-config, file-based, works everywhere (local dev, CI, Docker) | Not suitable for multi-node horizontal scaling; swap for PostgreSQL in production |
| **Redis cache-aside pattern** | Eliminates DB reads for hot URLs; 1-hour TTL keeps memory bounded | Cache invalidation complexity; click counts always use DB for accuracy |
| **`fakeredis` in tests** | Tests run without any infrastructure; works on every developer machine and CI runner | Fake is not 100% production-identical (e.g., Lua scripts) |
| **FastAPI + Pydantic** | Automatic OpenAPI docs, request validation, and type safety with minimal boilerplate | Heavier than raw Starlette for simple cases |

---

## 3. Generated Artifacts

### 3.1 Source Code

**`main.py`** — complete application (108 lines)

```python
# Core endpoints
POST /shorten           # Accept a long URL, return short URL
GET  /{short_id}        # Resolve short ID → redirect target (increments click_count)
GET  /analytics/{id}    # Return { short_id, original_url, click_count }
```

**`test_main.py`** — automated test suite (6 tests)

```python
test_create_short_url        # POST /shorten returns valid response
test_redirect_url            # GET /{id} resolves to correct original URL
test_invalid_url             # Non-URL input returns 422 validation error
test_analytics_click_count   # Click count increments on each visit
test_analytics_not_found     # Analytics for unknown ID returns 404
test_redirect_not_found      # Redirect for unknown ID returns 404
```

**`requirements.txt`**
```
fastapi==0.103.1
uvicorn==0.23.2
redis==5.0.0
sqlalchemy==2.0.20
pytest==7.4.2
httpx==0.25.0
fakeredis==2.20.0
```

**`Dockerfile`** — Python 3.11-slim, non-root user, no-buffer output  
**`docker-compose.yml`** — Wires FastAPI app + Redis 7 Alpine together

### 3.2 API Contracts

#### `POST /shorten`
```json
// Request
{ "url": "https://www.example.com/some/very/long/path" }

// Response 200
{
  "short_url": "http://localhost:8000/9f86d08",
  "original_url": "https://www.example.com/some/very/long/path"
}

// Response 422 (invalid URL)
{ "detail": [{ "msg": "URL scheme not permitted", "type": "url_scheme" }] }
```

#### `GET /{short_id}`
```json
// Response 200
{ "redirect_to": "https://www.example.com/some/very/long/path" }

// Response 404
{ "detail": "URL not found" }
```

#### `GET /analytics/{short_id}`
```json
// Response 200
{
  "short_id": "9f86d08",
  "original_url": "https://www.example.com/some/very/long/path",
  "click_count": 42
}

// Response 404
{ "detail": "URL not found" }
```

---

## 4. Prototype Output — Test Results ✅

The following output was captured from a clean run of the test suite (no Redis or database server required):

```
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-7.4.2, pluggy-1.6.0 -- /usr/bin/python
cachedir: .pytest_cache
rootdir: /home/runner/work/url-shortener-assignment/url-shortener-assignment
plugins: anyio-3.7.1
collecting ... collected 6 items

test_main.py::test_create_short_url PASSED                               [ 16%]
test_main.py::test_redirect_url PASSED                                   [ 33%]
test_main.py::test_invalid_url PASSED                                    [ 50%]
test_main.py::test_analytics_click_count PASSED                          [ 66%]
test_main.py::test_analytics_not_found PASSED                            [ 83%]
test_main.py::test_redirect_not_found PASSED                             [100%]

======================== 6 passed in 0.68s ============================
```

**All 6 tests pass.** Zero failures. CodeQL security scan: **0 alerts**.

> **Note on test isolation:** Tests use an in-memory SQLite database (via SQLAlchemy `StaticPool`) and `fakeredis`, so each test starts with a clean state and no external infrastructure is needed.

---

## 5. Setup Instructions

### Option A — Run Tests Locally (No Docker Required)

```bash
# 1. Clone the repository
git clone https://github.com/chaitukommineni630-create/url-shortener-assignment.git
cd url-shortener-assignment

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run tests
pytest test_main.py -v
```

Expected output: **6 passed**.

### Option B — Run the Full Server Locally (Docker)

```bash
# 1. Clone the repository
git clone https://github.com/chaitukommineni630-create/url-shortener-assignment.git
cd url-shortener-assignment

# 2. Start API + Redis
docker-compose up --build

# 3. Open the interactive API docs
# Visit: http://localhost:8000/docs
```

### Option C — Run the Full Server Locally (Without Docker)

```bash
# Requires a local Redis instance running on port 6379
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Open: http://localhost:8000/docs
```

### Live API Usage Examples (curl)

```bash
# Shorten a URL
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.google.com/search?q=fastapi"}'

# Output:
# {"short_url":"http://localhost:8000/2e8b3c1","original_url":"https://www.google.com/search?q=fastapi"}

# Resolve the short URL
curl http://localhost:8000/2e8b3c1
# {"redirect_to":"https://www.google.com/search?q=fastapi"}

# Check analytics (click count)
curl http://localhost:8000/analytics/2e8b3c1
# {"short_id":"2e8b3c1","original_url":"https://www.google.com/search?q=fastapi","click_count":1}
```

---

## 6. Example Scenarios

### Greenfield Scenario — New URL Shortener
**Input requirement:** *"Build a URL shortener with persistence."*  
**Execution:**
1. Decomposed into: hashing strategy → DB model → API endpoints → cache layer
2. AI generated the FastAPI+SQLAlchemy scaffold; engineer added `click_count` column and analytics endpoint
3. Output validated via 6 automated tests

### Brownfield Scenario — Adding Analytics to Existing Service
**Input requirement:** *"Add click analytics to the existing URL shortener."*  
**Execution:**
1. Identified existing `URLItem` model — added `click_count` column (zero-migration, SQLite auto-creates on startup)
2. Modified `GET /{short_id}` to increment count on every real visit
3. Added `GET /analytics/{short_id}` endpoint with `AnalyticsResponse` Pydantic schema
4. Added `test_analytics_click_count` test to verify count increments correctly

### Ambiguous Scenario — "Make it scalable"
**Input requirement:** *"Make the URL shortener scalable."*  
**Ambiguity identified:** "Scalable" could mean read throughput, write throughput, horizontal pod scaling, or geographic distribution.  
**Resolution:** Implemented the cache-aside pattern with Redis (addresses read throughput — the dominant load pattern). Documented the SQLite → PostgreSQL migration path as the next step for write scaling.

---

## 7. Risks, Trade-offs & Validation

### Functional Risks

| Risk | Mitigation |
|------|-----------|
| Hash collision (two URLs → same 7-char ID) | Probability ~1/268M; acceptable for prototype. Production fix: use UUID or check-and-retry |
| SQLite write contention under concurrent load | SQLite WAL mode or PostgreSQL for production |
| Cache serving stale data after URL deletion | No delete endpoint currently; add cache invalidation on delete in production |

### AI-Related Risks

| Risk | Mitigation Applied |
|------|-------------------|
| AI omitted analytics entirely | Manually identified gap; added `click_count` column and analytics endpoint |
| AI tests required live Redis | Replaced with `fakeredis` fixture; tests now run anywhere |
| AI-generated code may have security issues | CodeQL scan run; **0 alerts found** |

### Validation Approach
- **Unit tests:** 6 pytest tests covering happy path, error paths, and analytics
- **Static analysis:** CodeQL security scan — 0 alerts
- **Manual inspection:** All AI outputs reviewed before acceptance
- **Infrastructure-free testing:** `fakeredis` ensures tests are hermetic and reproducible

---

## 8. Assumptions & Limitations

- **Short IDs are deterministic** — same URL always generates the same short ID (idempotent `POST /shorten`)
- **SQLite is used for simplicity** — swap for PostgreSQL for multi-instance deployments
- **Redirect returns JSON** — a production service would return HTTP 301/302; the JSON response is intentional for testability
- **No authentication** — any caller can shorten any URL; add API key auth for production
- **No URL expiry** — short URLs live forever; add a `expires_at` column for time-limited links
- **Click count accuracy** — counts are accurate when DB record exists; if only a cache entry exists (edge case after DB restore), count may miss one increment

---

## 9. Repository Structure

```
url-shortener-assignment/
├── main.py                  # FastAPI application — all endpoints & models
├── test_main.py             # Pytest test suite (6 tests, fakeredis + in-memory SQLite)
├── requirements.txt         # Python dependencies
├── Dockerfile               # Container image definition
├── docker-compose.yml       # App + Redis service orchestration
├── TEST_RESULTS.md          # Captured test output from a clean run
├── ENGINEERING_SUMMARY.md   # This document
└── Assignment AI-Proficient Software Engineer 1.pdf  # Original brief
```

---

*Prepared as part of the AI-Proficient Software Engineer assignment. All code was authored with AI assistance and validated with full engineering ownership.*

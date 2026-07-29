# Test Results — URL Shortener Service

> **This file contains the real, captured HTTP requests sent to the API and the exact JSON responses returned — not verbal descriptions. Every status code and response body below is actual live output.**

---

## Environment

| Property | Value |
|----------|-------|
| Platform | linux |
| Python | 3.12.3 |
| pytest | 7.4.2 |
| pluggy | 1.6.0 |
| Run command | `python -m pytest test_main.py -v` |
| Infrastructure needed | None (fakeredis + in-memory SQLite) |

---

## pytest Run Output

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

======================== 6 passed, 2 warnings in 0.66s =========================
```

**Result: 6 passed, 0 failed ✅**

---

## Detailed Request & Response Proof

Each section below shows the exact HTTP request sent and the exact JSON response body + status code the API returned.

---

### Test 1 — `test_create_short_url` ✅

**What it proves:** `POST /shorten` with a valid URL generates a short URL and returns it.

**Request**
```
POST http://localhost:8000/shorten
Content-Type: application/json

{
    "url": "https://www.example.com"
}
```

**Response**
```
HTTP 200 OK

{
    "short_url": "http://localhost:8000/49365e2",
    "original_url": "https://www.example.com/"
}
```

---

### Test 2 — `test_redirect_url` ✅

**What it proves:** `GET /{short_id}` resolves the short ID back to the original URL.

**Request**
```
GET http://localhost:8000/49365e2
```

**Response**
```
HTTP 200 OK

{
    "redirect_to": "https://www.example.com/"
}
```

---

### Test 3 — `test_invalid_url` ✅

**What it proves:** `POST /shorten` with a non-URL string is rejected with HTTP 422 (validation error).

**Request**
```
POST http://localhost:8000/shorten
Content-Type: application/json

{
    "url": "not-a-url"
}
```

**Response**
```
HTTP 422 Unprocessable Entity

{
    "detail": [
        {
            "type": "url_parsing",
            "loc": ["body", "url"],
            "msg": "Input should be a valid URL, relative URL without a base",
            "input": "not-a-url",
            "ctx": {
                "error": "relative URL without a base"
            }
        }
    ]
}
```

---

### Test 4 — `test_analytics_click_count` ✅

**What it proves:** The click counter increments by 1 on each visit and the `/analytics/` endpoint returns the accurate count.

**Step 1 — Shorten the URL**

Request:
```
POST http://localhost:8000/shorten
Content-Type: application/json

{
    "url": "https://analytics.example.com"
}
```
Response:
```
HTTP 200 OK

{
    "short_url": "http://localhost:8000/40b296a",
    "original_url": "https://analytics.example.com/"
}
```

**Step 2 — First click (visit 1)**

Request:
```
GET http://localhost:8000/40b296a
```
Response:
```
HTTP 200 OK

{
    "redirect_to": "https://analytics.example.com/"
}
```

**Step 3 — Second click (visit 2)**

Request:
```
GET http://localhost:8000/40b296a
```
Response:
```
HTTP 200 OK

{
    "redirect_to": "https://analytics.example.com/"
}
```

**Step 4 — Check analytics (expect `click_count = 2`)**

Request:
```
GET http://localhost:8000/analytics/40b296a
```
Response:
```
HTTP 200 OK

{
    "short_id": "40b296a",
    "original_url": "https://analytics.example.com/",
    "click_count": 2
}
```

---

### Test 5 — `test_analytics_not_found` ✅

**What it proves:** `/analytics/{id}` returns HTTP 404 when the short ID does not exist.

**Request**
```
GET http://localhost:8000/analytics/notexist
```

**Response**
```
HTTP 404 Not Found

{
    "detail": "URL not found"
}
```

---

### Test 6 — `test_redirect_not_found` ✅

**What it proves:** `GET /{short_id}` returns HTTP 404 when the short ID does not exist.

**Request**
```
GET http://localhost:8000/doesnotexist123
```

**Response**
```
HTTP 404 Not Found

{
    "detail": "URL not found"
}
```

---

## Summary

| # | Test | Method | Endpoint | Request Body | Status Code Returned | Result |
|---|------|--------|----------|--------------|----------------------|--------|
| 1 | `test_create_short_url` | POST | `/shorten` | `{"url": "https://www.example.com"}` | **200** | ✅ PASSED |
| 2 | `test_redirect_url` | GET | `/49365e2` | — | **200** | ✅ PASSED |
| 3 | `test_invalid_url` | POST | `/shorten` | `{"url": "not-a-url"}` | **422** | ✅ PASSED |
| 4 | `test_analytics_click_count` | POST → GET×2 → GET | `/shorten` → `/40b296a` → `/analytics/40b296a` | `{"url": "https://analytics.example.com"}` | **200 / 200 / 200** | ✅ PASSED |
| 5 | `test_analytics_not_found` | GET | `/analytics/notexist` | — | **404** | ✅ PASSED |
| 6 | `test_redirect_not_found` | GET | `/doesnotexist123` | — | **404** | ✅ PASSED |

**6 / 6 tests passed. 0 failures.**

---

## Test Isolation

- **Database:** Each test gets a fresh in-memory SQLite database (`sqlite:///:memory:` with `StaticPool`). Tables are created before and dropped after each test — zero state leakage.
- **Cache:** `fakeredis` replaces the real Redis client — no running Redis server needed.

---

## How to Reproduce

```bash
git clone https://github.com/chaitukommineni630-create/url-shortener-assignment.git
cd url-shortener-assignment
pip install -r requirements.txt
python -m pytest test_main.py -v
```

---

---

# Live Real-World URL Demo — Additional Proof Run

> **This section shows the API operating on real-world URLs (Google, GitHub, YouTube, Python Docs). Every request, response, status code, and correctness check below is captured from an actual live API run.**

---

## Section 1 — Shorten Real-World URLs

Four real URLs were sent to `POST /shorten`. The API generated a unique 7-character short ID for each.

---

**[Google]**

```
Request : POST http://localhost:8000/shorten
Body    : {"url": "https://www.google.com"}
```
```
HTTP 200 OK

{
    "short_url": "http://localhost:8000/d0e196a",
    "original_url": "https://www.google.com/"
}
```

---

**[GitHub Copilot]**

```
Request : POST http://localhost:8000/shorten
Body    : {"url": "https://www.github.com/features/copilot"}
```
```
HTTP 200 OK

{
    "short_url": "http://localhost:8000/98274ec",
    "original_url": "https://www.github.com/features/copilot"
}
```

---

**[YouTube]**

```
Request : POST http://localhost:8000/shorten
Body    : {"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}
```
```
HTTP 200 OK

{
    "short_url": "http://localhost:8000/0424974",
    "original_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```

---

**[Python Docs]**

```
Request : POST http://localhost:8000/shorten
Body    : {"url": "https://docs.python.org/3/library/hashlib.html"}
```
```
HTTP 200 OK

{
    "short_url": "http://localhost:8000/4a69340",
    "original_url": "https://docs.python.org/3/library/hashlib.html"
}
```

---

## Section 2 — Resolve Short URLs (Redirect Check)

Each short ID was resolved using `GET /{short_id}`. The API returned the correct original URL for every one.

| Short ID | Request | Status | Response `redirect_to` | Correct? |
|----------|---------|--------|------------------------|----------|
| `d0e196a` | `GET /d0e196a` | 200 | `https://www.google.com/` | ✅ |
| `98274ec` | `GET /98274ec` | 200 | `https://www.github.com/features/copilot` | ✅ |
| `0424974` | `GET /0424974` | 200 | `https://www.youtube.com/watch?v=dQw4w9WgXcQ` | ✅ |
| `4a69340` | `GET /4a69340` | 200 | `https://docs.python.org/3/library/hashlib.html` | ✅ |

**Full responses:**

```
GET http://localhost:8000/d0e196a  →  HTTP 200
{"redirect_to": "https://www.google.com/"}

GET http://localhost:8000/98274ec  →  HTTP 200
{"redirect_to": "https://www.github.com/features/copilot"}

GET http://localhost:8000/0424974  →  HTTP 200
{"redirect_to": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}

GET http://localhost:8000/4a69340  →  HTTP 200
{"redirect_to": "https://docs.python.org/3/library/hashlib.html"}
```

---

## Section 3 — Click Analytics (Google, 3 Clicks)

After the redirect resolution in Section 2 (1 click), `https://www.google.com` was visited 3 more times. The analytics endpoint confirmed a total of **4 clicks** — exactly as expected.

```
Click 1: GET http://localhost:8000/d0e196a  →  HTTP 200  {"redirect_to": "https://www.google.com/"}
Click 2: GET http://localhost:8000/d0e196a  →  HTTP 200  {"redirect_to": "https://www.google.com/"}
Click 3: GET http://localhost:8000/d0e196a  →  HTTP 200  {"redirect_to": "https://www.google.com/"}
```

Analytics check:

```
Request : GET http://localhost:8000/analytics/d0e196a
```
```
HTTP 200 OK

{
    "short_id": "d0e196a",
    "original_url": "https://www.google.com/",
    "click_count": 4
}
```

> `click_count = 4` = 1 click (Section 2 resolve) + 3 clicks (Section 3) ✅ **Correct**

---

## Section 4 — Idempotency Check

Sending the same URL twice must return the same short ID (SHA-256 is deterministic).

```
1st POST /shorten  {"url": "https://www.github.com/features/copilot"}
→ short_url: http://localhost:8000/98274ec

2nd POST /shorten  {"url": "https://www.github.com/features/copilot"}
→ short_url: http://localhost:8000/98274ec
```

**✅ Same short ID returned both times — idempotent as designed.**

---

## Section 5 — Input Validation (Reject Bad URLs)

The API must reject anything that is not a valid `http` or `https` URL.

| Input | Status | Error message | Correct? |
|-------|--------|---------------|----------|
| `google.com` (no scheme) | HTTP 422 | `Input should be a valid URL, relative URL without a base` | ✅ |
| `ftp://example.com` (wrong scheme) | HTTP 422 | `URL scheme should be 'http' or 'https'` | ✅ |
| `javascript:alert(1)` (injection attempt) | HTTP 422 | `URL scheme should be 'http' or 'https'` | ✅ |

```
POST /shorten  {"url": "google.com"}           →  HTTP 422  ✅
POST /shorten  {"url": "ftp://example.com"}    →  HTTP 422  ✅
POST /shorten  {"url": "javascript:alert(1)"}  →  HTTP 422  ✅
```

---

## Real-World Demo Summary

| Section | What was tested | Result |
|---------|----------------|--------|
| 1 — Shorten | 4 real URLs shortened (Google, GitHub, YouTube, Python Docs) | ✅ All 4 correct |
| 2 — Resolve | 4 short IDs resolved to original URLs | ✅ All 4 correct |
| 3 — Analytics | Click count tracked across visits | ✅ count = 4 (1+3) |
| 4 — Idempotency | Same URL → same short ID | ✅ Confirmed |
| 5 — Validation | Invalid URLs rejected with HTTP 422 | ✅ All 3 rejected |

**All behaviours match requirements. No mismatches found.**

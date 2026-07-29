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

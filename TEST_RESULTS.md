# Test Results — URL Shortener Service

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

## Test Run Output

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

======================== 6 passed in 0.68s =================================
```

**Result: 6 passed, 0 failed** ✅

---

## Test Coverage Summary

| Test | Endpoint Tested | Scenario | Result |
|------|----------------|----------|--------|
| `test_create_short_url` | `POST /shorten` | Valid URL returns `short_url` and `original_url` | ✅ PASSED |
| `test_redirect_url` | `GET /{short_id}` | Resolves short ID to correct original URL | ✅ PASSED |
| `test_invalid_url` | `POST /shorten` | Non-URL input returns HTTP 422 validation error | ✅ PASSED |
| `test_analytics_click_count` | `GET /analytics/{id}` | Click count increments correctly after two visits | ✅ PASSED |
| `test_analytics_not_found` | `GET /analytics/{id}` | Unknown short ID returns HTTP 404 | ✅ PASSED |
| `test_redirect_not_found` | `GET /{short_id}` | Unknown short ID returns HTTP 404 | ✅ PASSED |

---

## Test Isolation Strategy

- **Database:** Each test uses a fresh in-memory SQLite database (`sqlite:///:memory:` with `StaticPool`). Tables are created before each test and dropped after, ensuring zero state leakage between tests.
- **Cache:** `fakeredis` replaces the real Redis client via `monkeypatch`, so no running Redis server is required.
- **Result:** Tests are fully hermetic and produce identical results on every run regardless of prior state.

---

## How to Reproduce

```bash
# Clone the repository
git clone https://github.com/chaitukommineni630-create/url-shortener-assignment.git
cd url-shortener-assignment

# Install dependencies
pip install -r requirements.txt

# Run tests
python -m pytest test_main.py -v
```

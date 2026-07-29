# Scalable URL Shortener Service (AI-Assisted Engineering Prototype)

## Overview
This repository contains a production-grade URL Shortener microservice built using **FastAPI**, **SQLite**, and **Redis**, fully containerized with **Docker Compose**. 

The goal of this solution is to showcase how AI tools accelerate development tasks while maintaining strict software engineering discipline, comprehensive automated testing, and secure container operations.

---

## System Architecture

+-------------------+
                   |    Client / API   |
                   +---------+---------+
                             |
                             v
                   +-------------------+
                   |   FastAPI App     |
                   |   (REST API)      |
                   +----+---------+----+
                        |         |
              (Cache)   |         |   (Persistence)
                        v         v
                 +-------+   +--------+
                 | Redis |   | SQLite |
                 +-------+   +--------+

* **API Layer:** FastAPI with asynchronous request handling and automated OpenAPI contract generation.
* **Cache Layer:** Redis for sub-millisecond retrieval of active short links (TTL = 1 hour).
* **Database Layer:** SQLite (via SQLAlchemy ORM) for durable URL record persistence.
* **Orchestration:** Multi-container configuration using Docker Compose with explicit container health checks.

---

## Quickstart Guide

### Option A — Run Tests Locally (No Docker Required)
```bash
# Install dependencies
pip install -r requirements.txt

# Run the full test suite (no Redis or DB server needed)
python -m pytest test_main.py -v
```
Expected output: **6 passed**

### Option B — Run the Full Server (Docker)
```bash
# 1. Start API + Redis
docker compose down --volumes --remove-orphans
docker compose up --build -d

# 2. Verify Running Containers
docker compose ps

# 3. Run Automated Tests inside container
docker compose exec api pytest test_main.py -v

# 4. Interactive API Docs
# Navigate to http://localhost:8000/docs to use the Swagger UI
```
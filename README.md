# Scalable URL Shortener Service (AI-Assisted Engineering Prototype)

## Overview
This repository contains a production-grade URL Shortener microservice built using **FastAPI**, **PostgreSQL**, and **Redis**, fully containerized with **Docker Compose**. 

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
                 +-------+   +-------+
                 | Redis |   | Postgres
                 +-------+   +-------+

* **API Layer:** FastAPI with asynchronous request handling and automated OpenAPI contract generation.
* **Cache Layer:** Redis for sub-millisecond retrieval of active short links (TTL = 1 hour).
* **Database Layer:** PostgreSQL instance for durable URL record persistence.
* **Orchestration:** Multi-container configuration using Docker Compose with explicit container health checks.

---

## Quickstart Guide

### 1. Start Services
```bash
docker compose down --volumes --remove-orphans
docker compose up --build -d

2. Verify Running Containers

docker compose ps

3. Run Automated Tests

docker compose exec api pytest

4. Interactive API Docs

Navigating to http://localhost:8000/docs launches the interactive Swagger UI to manually issue POST /shorten and GET /{short_id} API calls.
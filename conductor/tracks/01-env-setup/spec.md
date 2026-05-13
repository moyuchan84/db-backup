# Track 01 Specification: Environment Setup

## Objective
Set up the local development environment using `uv` for Python package management, and Docker Compose for running Airflow, Minio, and a mock PostgreSQL database.

## Requirements
1.  **Python Environment**:
    *   Use `uv` to create a virtual environment (`.venv`).
    *   Install Airflow and necessary providers (postgres, amazon).
2.  **Docker Compose**:
    *   Airflow services (webserver, scheduler, postgres for metadata).
    *   Minio service (S3 compatible storage for local testing).
    *   Mock PostgreSQL database for testing backups.
    *   Custom Dockerfile for Airflow to ensure `postgresql-client` (for `pg_dump`) is installed in the worker environment.

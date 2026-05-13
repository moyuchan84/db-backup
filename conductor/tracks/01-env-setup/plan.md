# Track 01 Implementation Plan: Environment Setup

## 1. Local Python Environment (uv)
*   **Create `pyproject.toml`**: Define dependencies (`apache-airflow`, `apache-airflow-providers-postgres`, `apache-airflow-providers-amazon`, `boto3`).
*   **Action**: Instruct the user or use shell commands to run `uv venv` and `uv pip install -e .` (or `uv add ...`).

## 2. Docker Setup
*   **Create `Dockerfile`**:
    *   Base image: `apache/airflow:2.8.0-python3.9` (or latest stable).
    *   Run `apt-get update && apt-get install -y postgresql-client` to install `pg_dump`.
*   **Create `docker-compose.yml`**:
    *   **Postgres (Metadata)**: For Airflow internal state.
    *   **Airflow Webserver & Scheduler**: Built from the custom Dockerfile. Mount local `dags` folder.
    *   **Minio**: Expose port 9000 and 9001. Set default root user and password. Include an `init-minio` container or script to pre-create a backup bucket (e.g., `company-backup-bucket`).
    *   **Mock Postgres DB**: Expose port 5432. Add init scripts to create sample databases (`service_auth_db`, `inventory_db`) and populate some dummy data.

## 3. Configuration
*   Create an `.env` file to hold basic Airflow and Minio configuration variables.

# Workflow

1.  **Environment Setup**:
    *   Create a virtual environment using `uv`.
    *   Configure Docker Compose for local Airflow, Minio, and Mock PostgreSQL instances.
2.  **Implementation**:
    *   Develop dynamic DAGs.
    *   Implement `pg_dump` execution logic using `BashOperator` and `PostgresHook`.
    *   Implement S3 upload and cleanup logic using `S3Hook`.
3.  **Local Testing & Debugging**:
    *   Run Airflow locally using the `uv` environment or Docker Compose.
    *   Test DAGs against the Mock DB and Minio.
4.  **Deployment Prep**:
    *   Document Connection configurations (Postgres, S3).

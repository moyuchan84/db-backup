# Product Definition

## Goal
Develop an Airflow project to back up remote PostgreSQL databases and store them in S3 (or Minio for local testing), managing retention periods per database.

## Key Requirements
1.  **Environment Separation**: Support local development with Docker Compose + Minio, and production deployment on K8s + AWS S3.
2.  **Remote Backup**: Execute `pg_dump` from Airflow Workers, not the DB servers.
3.  **Hook-based Design**: Use `PostgresHook` for DB connections and `S3Hook` for storage.
4.  **Retention Management**: Automatically delete backups older than a configured retention period per DB.
5.  **Dynamic DAGs**: Dynamically generate tasks for multiple DBs based on a centralized configuration dictionary.
6.  **Local Debugging**: Use `uv` for Python environment management and enable local debugging of Airflow DAGs.

# DBaaS Backup Project

This project automates the backup of remote PostgreSQL databases to S3 (or Minio) using Apache Airflow.

## Local Setup

1. **Prerequisites**: Docker, Docker Compose, `uv`.
2. **Initialize Environment**:
   ```bash
   uv venv
   uv pip install -e .
   ```
3. **Start Services**:
   ```bash
   docker-compose up -d
   ```
   * Airflow Webserver: [http://localhost:8081](http://localhost:8081) (User/Pass: `airflow`/`airflow`)
   * Minio Console: [http://localhost:9011](http://localhost:9011) (User/Pass: `minioadmin`/`minioadmin`)

## Airflow Connection Settings

You must register the following connections in the Airflow UI (**Admin -> Connections**):

### 1. PostgreSQL Connections
Register connections for each database defined in `DB_BACKUP_LIST`.
For the local mock DB:
* **Connection ID**: `postgres_auth_prod` (and `postgres_inv_prod`)
* **Connection Type**: `Postgres`
* **Host**: `mock-db`
* **Port**: `5432`
* **Schema**: `service_auth_db` (or `inventory_db`)
* **Login**: `admin`
* **Password**: `password`

### 2. S3/Minio Connection
* **Connection ID**: `aws_s3_conn`
* **Connection Type**: `Amazon S3`
* **AWS Access Key ID**: `minioadmin`
* **AWS Secret Access Key**: `minioadmin`
* **Extra**:
  ```json
  {
    "endpoint_url": "http://minio:9000"
  }
  ```
  *(In production, omit `endpoint_url` to use AWS S3).*

## Project Structure

* `dags/`: Airflow DAGs.
* `scripts/`: Initialization scripts for Docker services.
* `Dockerfile`: Custom Airflow image with `postgresql-client`.
* `docker-compose.yml`: Local infrastructure.
* `pyproject.toml`: Python dependencies managed by `uv`.

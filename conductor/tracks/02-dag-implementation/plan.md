# Track 02 Implementation Plan: DAG Implementation

## 1. Setup DAG Structure
*   Create `dags/postgres_backup_to_s3_dag.py`.
*   Define the configuration dictionary `DB_BACKUP_LIST`.

## 2. Implement Task Logic
*   **`backup_postgres_db`**: A Python function returning a Bash command or a custom operator. Better yet, use `@task` (TaskFlow API) for logic and `BashOperator` for the actual dump.
    *   Extract URI from `PostgresHook(postgres_conn_id=conn_id).get_uri()`.
    *   Set `PGPASSWORD` as an environment variable for the `BashOperator`.
    *   Dump to `/tmp/backup_db_name_timestamp.sql.gz`.
*   **`upload_to_s3`**: A Python function using `@task`.
    *   Take the file path from the previous task.
    *   Use `S3Hook(aws_conn_id='aws_s3_conn')`.
    *   Upload file.
    *   Delete the local `/tmp/` file after upload.
*   **`cleanup_old_backups`**: A Python function using `@task`.
    *   Use `S3Hook`.
    *   List objects with prefix `backup/db_name/`.
    *   Check last modified dates against `retention_days`.
    *   Delete old objects.

## 3. Dynamic DAG Assembly
*   Loop through `DB_BACKUP_LIST`.
*   For each DB, create a `TaskGroup`.
*   Inside the group, sequence: `backup_task >> upload_task >> cleanup_task`.

# Track 02 Specification: DAG Implementation

## Objective
Develop a dynamic Airflow DAG that backs up remote PostgreSQL databases and uploads them to S3/Minio, enforcing retention policies.

## Requirements
1.  **Configuration Dict**: A central Python dictionary defining databases, connection IDs, S3 buckets, and retention periods.
2.  **Backup Task**: Use `BashOperator` to execute `pg_dump`. Retrieve credentials securely using `PostgresHook`.
3.  **Upload Task**: Use `S3Hook` or a custom Python callable to upload the dumped file to S3/Minio.
4.  **Cleanup Task**: Use `S3Hook` to list keys in the target bucket/prefix and delete files older than the configured retention period.
5.  **Dynamic Generation**: Iterate over the configuration dictionary to generate a task group for each database.

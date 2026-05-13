import os
import gzip
import shutil
from datetime import datetime, timedelta
from airflow import DAG
from airflow.decorators import task
from airflow.operators.bash import BashOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.providers.amazon.aws.hooks.s3 import S3Hook
from airflow.utils.task_group import TaskGroup

# 1. Configuration: Add your databases here
DB_BACKUP_LIST = {
    "service_auth_db": {
        "postgres_conn_id": "postgres_auth_prod",
        "retention_days": 3,
        "s3_bucket": "company-backup-bucket",
    },
    "inventory_db": {
        "postgres_conn_id": "postgres_inv_prod",
        "retention_days": 7,
        "s3_bucket": "company-backup-bucket",
    }
}

# Common AWS/S3 connection ID
S3_CONN_ID = "aws_s3_conn"

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "start_date": datetime(2026, 5, 13),
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    "postgres_backup_to_s3",
    default_args=default_args,
    description="Backup remote Postgres DBs to S3/Minio with retention management",
    schedule_interval="@daily",
    catchup=False,
    tags=["backup", "postgres", "s3"],
) as dag:

    for db_name, config in DB_BACKUP_LIST.items():
        with TaskGroup(group_id=f"backup_{db_name}") as tg:
            
            @task(task_id=f"prepare_backup_cmd_{db_name}")
            def prepare_backup_cmd(db_name, conn_id, **context):
                hook = PostgresHook(postgres_conn_id=conn_id)
                # get_uri() returns postgresql://user:pass@host:port/db
                # We need host, port, user, password, and db separately for pg_dump or use the URI
                conn = hook.get_connection(conn_id)
                
                timestamp = context['ts_nodash']
                backup_file = f"/tmp/{db_name}_{timestamp}.sql"
                
                # We will return the details needed for the BashOperator
                return {
                    "host": conn.host,
                    "port": conn.port or 5432,
                    "user": conn.login,
                    "password": conn.password,
                    "database": conn.schema,
                    "backup_file": backup_file,
                }

            prepare_task = prepare_backup_cmd(db_name, config["postgres_conn_id"])

            # Use BashOperator for pg_dump to handle large data efficiently
            backup_task = BashOperator(
                task_id=f"pg_dump_{db_name}",
                bash_command="""
                export PGPASSWORD="{{ params.password }}"
                pg_dump -h {{ params.host }} -p {{ params.port }} -U {{ params.user }} {{ params.database }} > {{ params.backup_file }}
                gzip {{ params.backup_file }}
                """,
                params={
                    "host": "{{ task_instance.xcom_pull(task_ids='" + f"{tg.group_id}.prepare_backup_cmd_{db_name}" + "')['host'] }}",
                    "port": "{{ task_instance.xcom_pull(task_ids='" + f"{tg.group_id}.prepare_backup_cmd_{db_name}" + "')['port'] }}",
                    "user": "{{ task_instance.xcom_pull(task_ids='" + f"{tg.group_id}.prepare_backup_cmd_{db_name}" + "')['user'] }}",
                    "password": "{{ task_instance.xcom_pull(task_ids='" + f"{tg.group_id}.prepare_backup_cmd_{db_name}" + "')['password'] }}",
                    "database": "{{ task_instance.xcom_pull(task_ids='" + f"{tg.group_id}.prepare_backup_cmd_{db_name}" + "')['database'] }}",
                    "backup_file": "{{ task_instance.xcom_pull(task_ids='" + f"{tg.group_id}.prepare_backup_cmd_{db_name}" + "')['backup_file'] }}",
                }
            )

            @task(task_id=f"upload_to_s3_{db_name}")
            def upload_to_s3(db_name, s3_bucket, backup_info, **context):
                s3_hook = S3Hook(aws_conn_id=S3_CONN_ID)
                local_file = f"{backup_info['backup_file']}.gz"
                
                # S3 Key: backup/db_name/YYYY-MM-DD_HHMM.sql.gz
                execution_date = context['logical_date']
                s3_key = f"backup/{db_name}/{execution_date.strftime('%Y-%m-%d_%H%M')}.sql.gz"
                
                s3_hook.load_file(
                    filename=local_file,
                    key=s3_key,
                    bucket_name=s3_bucket,
                    replace=True
                )
                
                # Cleanup local temporary file
                if os.path.exists(local_file):
                    os.remove(local_file)
                
                return s3_key

            upload_task = upload_to_s3(
                db_name=db_name,
                s3_bucket=config["s3_bucket"],
                backup_info=prepare_task
            )

            @task(task_id=f"cleanup_old_backups_{db_name}")
            def cleanup_old_backups(db_name, s3_bucket, retention_days):
                s3_hook = S3Hook(aws_conn_id=S3_CONN_ID)
                prefix = f"backup/{db_name}/"
                
                keys = s3_hook.list_keys(bucket_name=s3_bucket, prefix=prefix)
                if not keys:
                    return f"No backups found for {db_name}"

                cutoff_date = datetime.now() - timedelta(days=retention_days)
                deleted_count = 0

                for key in keys:
                    # Get object metadata to check last modified date
                    obj = s3_hook.get_key(key, bucket_name=s3_bucket)
                    if obj.last_modified.replace(tzinfo=None) < cutoff_date:
                        s3_hook.delete_objects(bucket=s3_bucket, keys=[key])
                        deleted_count += 1
                
                return f"Deleted {deleted_count} old backups for {db_name}"

            cleanup_task = cleanup_old_backups(
                db_name=db_name,
                s3_bucket=config["s3_bucket"],
                retention_days=config["retention_days"]
            )

            prepare_task >> backup_task >> upload_task >> cleanup_task

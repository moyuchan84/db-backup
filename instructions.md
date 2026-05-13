사내 PostgreSQL 데이터를 원격에서 백업하여 S3(또는 Minio)에 적재하고, DB별로 보관 주기(Retention)를 관리할 수 있는 Airflow 프로젝트 구성을 위한 가이드입니다.

이 프로젝트는 **PostgresHook**과 **S3Hook**을 활용하여 신뢰성을 높이고, **Docker Compose**를 통해 로컬에서 완벽하게 Mockup 테스트가 가능하도록 설계되었습니다.

---

## 1. 프로젝트 구조 및 전략

* **원격 백업**: Airflow가 설치된 K8s Pod 내에 `postgresql-client`를 설치하거나, Docker 이미지에 포함시켜 `pg_dump` 명령어를 실행합니다.
* **유연한 설정**: `Variable`이나 `Configuration dict`를 통해 DB별 백업 주기와 대상 정보를 관리합니다.
* **추상화**: 로컬 개발 시에는 Minio를, 사내 포팅 시에는 S3를 사용하도록 Airflow Connection ID만 변경하는 구조를 취합니다.

---

## 2. Gemini CLI에 전달할 마크다운 개발 스크립트

아래 내용을 복사하여 Gemini CLI에 입력하면 코드 생성을 위한 최적의 컨텍스트가 전달됩니다.

```markdown
# 프로젝트 페르소나 및 목표
너는 Airflow 전문 엔지니어이자 DevOps 전문가야. 
PostgreSQL 데이터를 원격으로 백업하여 S3(로컬 테스트는 Minio)에 저장하는 Airflow DAG 프로젝트를 개발해야 해.

# 핵심 요구사항
1. **환경 분리**: 로컬(Docker Compose + Minio)에서 개발 후, 사내 환경(K8s + AWS S3)으로 설정값(Connection ID 등)만 바꿔서 즉시 배포 가능해야 함.
2. **원격 백업 방식**: DB 서버가 아닌 별도 서버(Airflow Worker)에서 `pg_dump` 명령어를 호출하여 수행.
3. **Hook 중심 설계**: `PostgresHook`으로 접속 정보를 가져오고 `S3Hook`으로 파일을 업로드함.
4. **Retention 관리**: DB별로 보관 기간(예: 3일, 7일 등)을 설정하고, 기간이 지난 백업 파일은 자동 삭제하는 로직 포함.
5. **동적 DAG 생성**: 여러 DB를 한 번에 관리할 수 있도록 설정값(dict 형태)에 따라 Task가 동적으로 생성되어야 함.

# 요청 작업 상세

## Task 1: 로컬 개발용 Docker-Compose 구성
- Airflow (Celery 또는 Local Executor)
- Mockup PostgreSQL (백업 대상 데이터 포함)
- Minio (S3 호환 저장소)
- Airflow Worker 이미지 내 `postgresql-client` 설치를 위한 Dockerfile 포함

## Task 2: Airflow DAG Python 코드 생성
- **Config 설정**: `BACKUP_CONFIG = {'db_name': {'retention_days': 3, ...}}` 구조.
- **Backup Task**: `pg_dump`를 실행하고 결과를 임시 파일로 저장.
- **Upload Task**: `S3Hook`을 사용하여 S3/Minio에 업로드. (파일명 규칙: `backup/db_name/YYYY-MM-DD_HHMM.sql.gz`)
- **Cleanup Task**: `S3Hook.list_keys`를 사용하여 설정된 `retention_days`보다 오래된 파일 삭제.

## Task 3: 초기 설정 가이드
- Airflow UI에서 등록해야 할 Connection 정보 (Postgres용, S3용) 명시.
- 로컬 테스트를 위한 `minio` 버킷 생성 및 권한 설정 방법.

# 제약 사항
- 모든 코드는 Python 3.9+ 기준.
- `BashOperator`를 사용하되, `PostgresHook`에서 `get_uri()`를 추출하여 환경변수로 `PGPASSWORD`를 안전하게 전달할 것.

```

---

## 3. 핵심 아키텍처 미리보기 (Gemini가 생성할 내용의 요약)

### **데이터베이스별 보관 정책 관리 (Python Dict 예시)**

```python
# 이 설정값만 수정하면 새로운 DB 백업을 쉽게 추가할 수 있습니다.
DB_BACKUP_LIST = {
    "service_auth_db": {
        "conn_id": "postgres_auth_prod",
        "retention_days": 3,
        "s3_bucket": "company-backup-bucket",
    },
    "inventory_db": {
        "conn_id": "postgres_inv_prod",
        "retention_days": 7,
        "s3_bucket": "company-backup-bucket",
    }
}

```

### **로컬 테스트를 위한 팁**

* **Minio 활용**: 사내 S3와 동일한 API를 사용하므로, Airflow Connection 설정 시 `host`를 `http://minio:9000`으로, `extra` 항목에 `{"endpoint_url": "http://minio:9000"}`을 넣으면 코드 수정 없이 동작합니다.
* **임시 용량**: `pg_dump` 수행 시 로컬 Worker의 `/tmp` 공간을 사용하므로, 매우 큰 DB라면 `shm_size`나 별도 볼륨 마운트를 고려해야 합니다.

이 마크다운 스크립트를 Gemini CLI에 입력하시면 바로 실행 가능한 전체 소스 코드와 Docker 환경 설정을 얻으실 수 있습니다. 추가로 수정이 필요한 부분이 있다면 말씀해 주세요!
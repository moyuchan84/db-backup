# CI/CD & ArgoCD Deployment Guide (App of Apps Edition)

This guide describes how to deploy multiple projects using the **ArgoCD App of Apps** pattern.

## 1. Directory Structure
```text
.
├── .github/workflows/         # CI pipelines (Build & Push)
├── deploy/
│   ├── root-app.yaml          # The "Root" Application (App of Apps)
│   ├── apps/                  # Child Application definitions
│   │   ├── airflow-backup.yaml
│   │   ├── mailing-service.yaml
│   │   └── utility-service.yaml
│   └── manifests/             # Plain K8s manifests for each service
│       ├── airflow-backup/
│       ├── mailing-service/
│       └── utility-service/
└── ...
```

## 2. App of Apps Pattern
In this pattern, a single "Root" Application manages other Applications. This allows you to manage your entire infrastructure as a single unit in ArgoCD.

### Initializing the Root App
```bash
kubectl apply -f deploy/root-app.yaml
```
Once applied, ArgoCD will automatically detect and create the child applications (`airflow-backup-app`, `mailing-service-app`, etc.) defined in the `deploy/apps/` directory.

## 3. Child Applications
Each child application in `deploy/apps/` points to its respective manifests in `deploy/manifests/`. They are configured to deploy into the `dbaas-tenant` namespace.

## 4. Path Routing (Common Tenant)
All services are routed through the same gateway:
- **Airflow Backup**: `/backup`
- **Mailing Service**: `/mail`
- **Utility Service**: `/utility`

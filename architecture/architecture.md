# Architecture — kubeflow-enterprise

This repository packages a Kubeflow Pipelines (KFP) platform: the Kubernetes
delivery assets (Helm chart + Kustomize overlays) plus a Python SDK package that
authors and submits pipelines.

## Runtime components

| Component        | Kind        | Port          | Purpose                                        |
| ---------------- | ----------- | ------------- | ---------------------------------------------- |
| `ml-pipeline`    | Deployment  | 8888 (http)   | KFP API server: runs, experiments, pipelines.  |
| `ml-pipeline-ui` | Deployment  | 3000 → svc 80 | Web frontend, proxies the API server.          |
| `minio-service`  | (external)  | 9000          | Object storage for pipeline artifacts.         |
| `mysql`          | (external)  | 3306          | Metadata and pipeline database.                |

The MinIO and MySQL backends are assumed to be provided by the cluster (they are
referenced by the ConfigMap and the artifact PVC but are not templated by this
chart).

## Flow

```mermaid
flowchart LR
    Dev[Author: kfp.dsl] -->|kfpctl compile| IR[Pipeline IR YAML]
    IR -->|kfpctl submit| API[ml-pipeline API server :8888]
    UI[ml-pipeline-ui :80] --> API
    API --> Argo[Argo Workflows]
    Argo --> Pods[Component pods]
    Pods --> MinIO[(MinIO artifacts)]
    API --> MySQL[(MySQL metadata)]
```

## Delivery

- **Helm** (`helm/kubeflow-pipelines`) — parameterised install of the API server
  and UI, with RBAC, service account, config map, ingress, and artifact PVC.
- **Kustomize** (`manifests/`) — a base plus `dev`/`prod` overlays that patch
  namespace, replica counts, and resource limits for GitOps-style delivery.

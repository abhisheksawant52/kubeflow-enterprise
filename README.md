# Kubeflow Enterprise

Production-ready delivery assets and an example SDK for a **Kubeflow Pipelines**
(KFP) platform — a Helm chart, Kustomize overlays, and a Python package that
authors and submits pipelines with `kfpctl`.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/abhisheksawant52/kubeflow-enterprise/actions/workflows/ci.yml/badge.svg)](https://github.com/abhisheksawant52/kubeflow-enterprise/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Helm](https://img.shields.io/badge/Helm-3-0F1689.svg)](https://helm.sh/)
[![Kubeflow](https://img.shields.io/badge/Kubeflow-Pipelines-1A73E8.svg)](https://www.kubeflow.org/docs/components/pipelines/)

## Overview

Kubeflow Pipelines is the workflow engine at the heart of many MLOps platforms,
but standing it up cleanly and letting teams author pipelines against it takes a
fair amount of glue. This repository packages that glue: opinionated Kubernetes
delivery for the two core KFP components (the `ml-pipeline` API server and the
`ml-pipeline-ui` frontend) alongside a small Python SDK for building and
submitting runs.

It is aimed at platform and ML engineers who want a reviewable, GitOps-friendly
starting point: a parameterised **Helm** chart for direct installs and
**Kustomize** base + overlays for environment promotion, plus a worked example
pipeline (`data prep -> train -> evaluate -> register`) authored with the KFP
SDK.

The manifests reference realistic component images, ports, and backends (MinIO
for artifacts, MySQL for metadata) so the structure mirrors a real deployment,
while remaining a scaffold rather than a turnkey product.

## Architecture

```mermaid
flowchart LR
    subgraph Authoring
        Dev[kfp.dsl pipeline] -->|kfpctl compile| IR[Pipeline IR YAML]
    end
    IR -->|kfpctl submit| API[ml-pipeline API server :8888]
    UI[ml-pipeline-ui :80] --> API
    API --> Argo[Argo Workflows]
    Argo --> Pods[Component pods]
    Pods --> MinIO[(MinIO artifacts)]
    API --> MySQL[(MySQL metadata)]
```

Components:

- **`ml-pipeline`** — the KFP API server; serves runs, experiments, and
  pipelines on port `8888`.
- **`ml-pipeline-ui`** — the web frontend; container port `3000`, exposed on
  service port `80`.
- **`kfp_pipelines`** — the Python package: pipeline definitions, a
  `PipelineClient` over `kfp.Client`, and the `kfpctl` CLI.
- **Helm chart / Kustomize overlays** — the two deployment paths for the above.

See [architecture/architecture.md](architecture/architecture.md) for the full
component breakdown.

## Features

- Helm chart for the KFP API server and UI with service, ingress, RBAC
  (role + rolebinding), service account, config map, and an artifact PVC.
- Kustomize base with `dev` and `prod` overlays that patch namespace, replicas,
  and resource limits.
- Example training pipeline (`prepare_data -> train_model -> evaluate_model ->
  register_model`) built from typed `kfp.dsl` components.
- `kfpctl` CLI to compile the pipeline to IR and submit runs.
- Multi-stage, non-root Dockerfile for the component image.
- CI with Python lint/test, `helm lint` + template render, Kustomize build, and
  a Docker build.

## Tech Stack

Python 3.11+ · Kubeflow Pipelines SDK (`kfp`) · Click · Helm 3 · Kustomize ·
Kubernetes · Docker · GitHub Actions

## Getting Started

### Prerequisites

- Python 3.11 or newer
- `helm` 3.x and `kubectl` (with `kustomize` built in) for the manifests
- Access to a Kubernetes cluster running (or hosting) Kubeflow Pipelines

### Install (Python SDK)

```bash
python -m venv .venv && source .venv/bin/activate
make install            # pip install -e ".[dev]"
```

### Configure

```bash
cp .env.example .env    # set KFP_HOST / KFP_NAMESPACE
```

### Compile & submit a pipeline

```bash
kfpctl compile --output training_pipeline.yaml

kubectl -n kubeflow port-forward svc/ml-pipeline 8888:8888
export KFP_HOST=http://localhost:8888
kfpctl submit --experiment demo
```

### Deploy the platform

```bash
# Helm
helm upgrade --install kfp helm/kubeflow-pipelines --namespace kubeflow --create-namespace

# or Kustomize
kubectl apply -k manifests/overlays/dev
```

## Project Structure

```
.
├── helm/kubeflow-pipelines/     # Helm chart for API server + UI
│   ├── Chart.yaml
│   ├── values.yaml
│   └── templates/               # deployments, service, ingress, rbac, pvc, ...
├── manifests/                   # Kustomize delivery
│   ├── base/                    # namespace, components, service account, config
│   └── overlays/{dev,prod}/     # per-environment patches
├── src/kfp_pipelines/           # Python package
│   ├── pipelines/training_pipeline.py
│   ├── client.py                # kfp.Client wrapper
│   └── cli.py                   # kfpctl entrypoint
├── tests/                       # pytest suite (no cluster required)
├── Dockerfile                   # component image
├── architecture/architecture.md
├── docs/runbook.md
└── .github/workflows/ci.yml
```

## Configuration

| Variable         | Default                  | Description                                  |
| ---------------- | ------------------------ | -------------------------------------------- |
| `KFP_HOST`       | `http://localhost:8888`  | Base URL of the `ml-pipeline` API server.    |
| `KFP_NAMESPACE`  | `kubeflow`               | Namespace hosting the pipelines backend.     |
| `KFP_LOG_LEVEL`  | `INFO`                   | `kfpctl` logging verbosity.                  |

Chart values (ports, images, resources, ingress, persistence) are documented in
[`helm/kubeflow-pipelines/values.yaml`](helm/kubeflow-pipelines/values.yaml).
See [`.env.example`](.env.example) for the SDK settings.

## Deployment

- **Helm** — `helm/kubeflow-pipelines` installs the API server and UI with RBAC,
  config map, ingress, and artifact PVC. Override values with `--set` or a
  custom values file.
- **Kustomize** — `manifests/base` holds the shared resources; the `dev` overlay
  deploys into `kubeflow-dev` with trimmed resources, and `prod` scales replicas
  and raises limits in `kubeflow`.

See the [operations runbook](docs/runbook.md) for install, health-check, and
troubleshooting procedures.

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md).

## Security

Please report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).

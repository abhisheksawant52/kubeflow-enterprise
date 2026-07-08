# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-07-08

### Added

- Helm chart `helm/kubeflow-pipelines` deploying the `ml-pipeline` API server
  (port 8888) and `ml-pipeline-ui` (service port 80) with service, ingress,
  RBAC, service account, config map, and artifact PVC templates.
- Kustomize base plus `dev` and `prod` overlays for the KFP components.
- `kfp_pipelines` Python package with an example `training_pipeline`
  (data prep -> train -> evaluate -> register), a `PipelineClient` wrapper over
  `kfp.Client`, and the `kfpctl` CLI.
- Dockerfile for the pipeline components, pytest suite, documentation, CI
  pipeline, pre-commit hooks, and open-source project files.

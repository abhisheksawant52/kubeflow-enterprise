# Operations Runbook

Operational procedures for the Kubeflow Pipelines platform. All commands assume
`kubectl` is pointed at the target cluster and the platform runs in the
`kubeflow` namespace.

## Install / upgrade (Helm)

```bash
helm lint helm/kubeflow-pipelines
helm upgrade --install kfp helm/kubeflow-pipelines \
  --namespace kubeflow --create-namespace \
  --set ingress.enabled=true --set ingress.host=pipelines.example.com
```

## Install (Kustomize)

```bash
kubectl apply -k manifests/overlays/dev    # development
kubectl apply -k manifests/overlays/prod   # production
```

## Health checks

```bash
kubectl -n kubeflow get deploy ml-pipeline ml-pipeline-ui
kubectl -n kubeflow rollout status deploy/ml-pipeline
```

The API server exposes `/apis/v1beta1/healthz` on port 8888; both deployments
use it for readiness and liveness probes.

## Submitting a pipeline

```bash
kubectl -n kubeflow port-forward svc/ml-pipeline 8888:8888
export KFP_HOST=http://localhost:8888
kfpctl submit --experiment demo
```

## Common issues

| Symptom                              | Likely cause                     | Action                                             |
| ------------------------------------ | -------------------------------- | -------------------------------------------------- |
| API server `CrashLoopBackOff`        | MySQL unreachable                | Check `DBCONFIG_HOST` in the ConfigMap / secret.   |
| Runs stuck in `Pending`              | Missing artifact bucket / creds  | Verify MinIO service and `mlpipeline-minio-artifact` secret. |
| UI 502 / cannot reach backend        | Service selector mismatch        | Confirm `ml-pipeline` service endpoints exist.     |
| Artifacts not persisted              | PVC unbound                      | Check `kubectl -n kubeflow get pvc`.               |

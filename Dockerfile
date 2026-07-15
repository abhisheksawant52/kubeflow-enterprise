# syntax=docker/dockerfile:1
# Image backing the KFP Python components (see BASE_IMAGE in
# src/kfp_pipelines/pipelines/training_pipeline.py).

FROM python:3.14-slim AS builder
WORKDIR /build
COPY pyproject.toml requirements.txt README.md ./
COPY src ./src
RUN python -m pip install --upgrade pip build \
    && python -m build --wheel --outdir /dist

FROM python:3.14-slim AS runtime
LABEL org.opencontainers.image.source="https://github.com/abhisheksawant52/kubeflow-enterprise" \
      org.opencontainers.image.description="Kubeflow Pipelines components and kfpctl" \
      org.opencontainers.image.licenses="MIT"

# Create a non-root user to run the components.
RUN groupadd --gid 1000 kfp \
    && useradd --uid 1000 --gid 1000 --create-home kfp

WORKDIR /home/kfp
COPY --from=builder /dist/*.whl /tmp/
RUN python -m pip install --no-cache-dir /tmp/*.whl && rm -rf /tmp/*.whl

USER kfp
ENTRYPOINT ["kfpctl"]
CMD ["--help"]

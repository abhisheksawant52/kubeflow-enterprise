"""kfp_pipelines — Kubeflow Pipelines definitions and submission tooling.

This package provides:

- An example end-to-end training pipeline authored with the KFP SDK
  (``kfp.dsl``): data preparation -> training -> evaluation -> model
  registration.
- A thin :class:`~kfp_pipelines.client.PipelineClient` wrapper over
  ``kfp.Client`` for compiling and submitting runs.
- A ``kfpctl`` command-line interface for local workflows.
"""

from __future__ import annotations

__version__ = "0.1.0"

__all__ = ["__version__"]

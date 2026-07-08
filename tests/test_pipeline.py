"""Structural tests for the example training pipeline.

These tests validate component wiring and pipeline metadata without contacting
a Kubeflow cluster. They rely only on the KFP SDK's in-process objects.
"""

from __future__ import annotations

import pytest

kfp = pytest.importorskip("kfp")

from kfp_pipelines.pipelines import training_pipeline  # noqa: E402
from kfp_pipelines.pipelines.training_pipeline import (  # noqa: E402
    evaluate_model,
    prepare_data,
    register_model,
    train_model,
)


def test_pipeline_metadata() -> None:
    """The pipeline exposes the expected name and parameters."""
    assert training_pipeline.name == "training-pipeline"
    signature = training_pipeline.pipeline_spec.root.input_definitions.parameters
    assert "source_uri" in signature
    assert "accuracy_threshold" in signature


def test_components_are_kfp_components() -> None:
    """Each step is a compiled KFP component with a container spec."""
    for component in (prepare_data, train_model, evaluate_model, register_model):
        assert hasattr(component, "component_spec")
        assert component.component_spec.implementation.container is not None


def test_pipeline_has_four_tasks() -> None:
    """The compiled DAG contains exactly the four wired steps."""
    tasks = training_pipeline.pipeline_spec.root.dag.tasks
    assert set(tasks) == {
        "prepare-data",
        "train-model",
        "evaluate-model",
        "register-model",
    }

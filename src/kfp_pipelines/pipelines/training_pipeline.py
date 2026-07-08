"""End-to-end training pipeline authored with the KFP SDK.

The pipeline wires four lightweight Python components into a directed acyclic
graph:

``data prep`` -> ``train`` -> ``evaluate`` -> ``register``

Each step is a self-contained :func:`kfp.dsl.component`; artifacts (datasets,
models, metrics) flow between steps through typed ``Input``/``Output``
parameters so the KFP backend can track lineage. The functions here are
deliberately dependency-light placeholders — they demonstrate wiring and
signatures rather than a real model, so the module imports without a cluster.
"""

from __future__ import annotations

from kfp import dsl
from kfp.dsl import Dataset, Input, Metrics, Model, Output

# Container image that backs each Python component. Keep this in sync with the
# image published from the repository ``Dockerfile``.
BASE_IMAGE = "ghcr.io/abhisheksawant52/kubeflow-enterprise/kfp-components:0.1.0"


@dsl.component(base_image=BASE_IMAGE)
def prepare_data(
    source_uri: str,
    train_split: float,
    train_data: Output[Dataset],
    eval_data: Output[Dataset],
) -> None:
    """Download the raw source and materialise train/eval splits.

    Args:
        source_uri: Location of the raw dataset (e.g. an S3/GCS/MinIO URI).
        train_split: Fraction of rows routed to the training split.
        train_data: Output artifact for the training split.
        eval_data: Output artifact for the evaluation split.
    """
    import csv
    import random

    random.seed(42)
    header = ["feature_a", "feature_b", "label"]
    rows = [[random.random(), random.random(), random.randint(0, 1)] for _ in range(100)]
    cutoff = int(len(rows) * train_split)

    for artifact, subset in ((train_data, rows[:cutoff]), (eval_data, rows[cutoff:])):
        with open(artifact.path, "w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(subset)
        artifact.metadata["rows"] = len(subset)
        artifact.metadata["source_uri"] = source_uri


@dsl.component(base_image=BASE_IMAGE)
def train_model(
    train_data: Input[Dataset],
    epochs: int,
    learning_rate: float,
    model: Output[Model],
) -> None:
    """Train a model on the prepared training split.

    Args:
        train_data: Training split produced by :func:`prepare_data`.
        epochs: Number of training epochs.
        learning_rate: Optimizer learning rate.
        model: Output artifact for the serialised model.
    """
    import json

    with open(train_data.path) as handle:
        row_count = sum(1 for _ in handle) - 1

    weights = {"bias": 0.1, "epochs": epochs, "learning_rate": learning_rate}
    with open(model.path, "w") as handle:
        json.dump(weights, handle)

    model.metadata["framework"] = "demo-linear"
    model.metadata["trained_on_rows"] = row_count


@dsl.component(base_image=BASE_IMAGE)
def evaluate_model(
    model: Input[Model],
    eval_data: Input[Dataset],
    metrics: Output[Metrics],
) -> float:
    """Evaluate the trained model and log metrics.

    Args:
        model: Trained model artifact.
        eval_data: Evaluation split produced by :func:`prepare_data`.
        metrics: Output metrics artifact surfaced in the KFP UI.

    Returns:
        The computed accuracy, used downstream to gate registration.
    """
    import json

    with open(model.path) as handle:
        json.load(handle)
    with open(eval_data.path) as handle:
        eval_rows = sum(1 for _ in handle) - 1

    accuracy = 0.5 + min(eval_rows, 50) / 100.0
    metrics.log_metric("accuracy", accuracy)
    metrics.log_metric("eval_rows", float(eval_rows))
    return accuracy


@dsl.component(base_image=BASE_IMAGE)
def register_model(
    model: Input[Model],
    accuracy: float,
    accuracy_threshold: float,
    model_name: str,
) -> str:
    """Register the model if it clears the accuracy threshold.

    Args:
        model: Trained model artifact.
        accuracy: Accuracy reported by :func:`evaluate_model`.
        accuracy_threshold: Minimum accuracy required to register.
        model_name: Registry name to publish the model under.

    Returns:
        A human-readable registration status string.
    """
    if accuracy < accuracy_threshold:
        return f"skipped: accuracy {accuracy:.3f} < threshold {accuracy_threshold:.3f}"
    return f"registered: {model_name} (accuracy={accuracy:.3f})"


@dsl.pipeline(
    name="training-pipeline",
    description="Data prep -> train -> evaluate -> register example pipeline.",
)
def training_pipeline(
    source_uri: str = "minio://mlpipeline/datasets/raw.csv",
    model_name: str = "demo-classifier",
    train_split: float = 0.8,
    epochs: int = 5,
    learning_rate: float = 0.01,
    accuracy_threshold: float = 0.7,
) -> None:
    """Compose the four components into a training DAG.

    Args:
        source_uri: Location of the raw dataset.
        model_name: Registry name for the produced model.
        train_split: Fraction of data used for training.
        epochs: Training epochs.
        learning_rate: Optimizer learning rate.
        accuracy_threshold: Minimum accuracy required for registration.
    """
    prep = prepare_data(source_uri=source_uri, train_split=train_split)

    train = train_model(
        train_data=prep.outputs["train_data"],
        epochs=epochs,
        learning_rate=learning_rate,
    )

    evaluation = evaluate_model(
        model=train.outputs["model"],
        eval_data=prep.outputs["eval_data"],
    )

    register_model(
        model=train.outputs["model"],
        accuracy=evaluation.output,
        accuracy_threshold=accuracy_threshold,
        model_name=model_name,
    )

"""``kfpctl`` — command-line interface for the KFP pipelines package.

Provides subcommands to compile the example pipeline to an IR package and to
submit a run against a Kubeflow Pipelines API server. The submit path defers
all network access to :class:`~kfp_pipelines.client.PipelineClient`.
"""

from __future__ import annotations

import logging
import os

import click

from .client import ClientConfig, PipelineClient
from .pipelines import training_pipeline


def _configure_logging() -> None:
    logging.basicConfig(
        level=os.environ.get("KFP_LOG_LEVEL", "INFO"),
        format="%(levelname)s %(name)s: %(message)s",
    )


@click.group()
@click.version_option(package_name="kfp-pipelines", prog_name="kfpctl")
def main() -> None:
    """Compile and submit Kubeflow Pipelines from the command line."""
    _configure_logging()


@main.command()
@click.option(
    "--output",
    "-o",
    "output",
    default="training_pipeline.yaml",
    show_default=True,
    help="Destination path for the compiled IR package.",
)
def compile(output: str) -> None:
    """Compile the example training pipeline to an IR YAML package."""
    path = PipelineClient.compile(training_pipeline, output)
    click.echo(f"Compiled training pipeline -> {path}")


@main.command()
@click.option("--host", default=None, help="KFP API server URL (default: $KFP_HOST).")
@click.option("--namespace", default=None, help="Namespace (default: $KFP_NAMESPACE).")
@click.option("--experiment", default="Default", show_default=True, help="Experiment name.")
@click.option("--run-name", default=None, help="Optional run name.")
@click.option("--source-uri", default=None, help="Override the pipeline source_uri.")
@click.option("--model-name", default=None, help="Override the registered model name.")
def submit(
    host: str | None,
    namespace: str | None,
    experiment: str,
    run_name: str | None,
    source_uri: str | None,
    model_name: str | None,
) -> None:
    """Submit a run of the example training pipeline."""
    config = ClientConfig.from_env()
    if host:
        config.host = host
    if namespace:
        config.namespace = namespace

    arguments: dict[str, str] = {}
    if source_uri:
        arguments["source_uri"] = source_uri
    if model_name:
        arguments["model_name"] = model_name

    client = PipelineClient(config)
    run_id = client.submit(
        training_pipeline,
        experiment_name=experiment,
        run_name=run_name,
        arguments=arguments,
    )
    click.echo(f"Submitted run: {run_id}")


if __name__ == "__main__":  # pragma: no cover
    main()

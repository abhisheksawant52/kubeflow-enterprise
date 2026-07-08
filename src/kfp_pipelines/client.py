"""Thin wrapper over ``kfp.Client`` for compiling and submitting pipelines.

The wrapper centralises connection configuration (endpoint, namespace) and
exposes small, well-typed helpers used by the ``kfpctl`` CLI. It imports
``kfp`` lazily so the module can be inspected and unit-tested without the SDK's
optional runtime extras or a reachable cluster.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable

if TYPE_CHECKING:  # pragma: no cover - typing only
    from kfp.client import Client

logger = logging.getLogger(__name__)

DEFAULT_HOST = "http://localhost:8888"
DEFAULT_NAMESPACE = "kubeflow"


@dataclass(slots=True)
class ClientConfig:
    """Connection settings for the Kubeflow Pipelines API server.

    Attributes:
        host: Base URL of the ``ml-pipeline`` API server (port 8888).
        namespace: Kubernetes namespace hosting the pipelines backend.
    """

    host: str = DEFAULT_HOST
    namespace: str = DEFAULT_NAMESPACE

    @classmethod
    def from_env(cls) -> "ClientConfig":
        """Build a config from ``KFP_HOST`` / ``KFP_NAMESPACE`` env vars."""
        return cls(
            host=os.environ.get("KFP_HOST", DEFAULT_HOST),
            namespace=os.environ.get("KFP_NAMESPACE", DEFAULT_NAMESPACE),
        )


class PipelineClient:
    """High-level facade around :class:`kfp.client.Client`."""

    def __init__(self, config: ClientConfig | None = None) -> None:
        """Store configuration; the underlying SDK client is created lazily.

        Args:
            config: Connection settings. Defaults to :meth:`ClientConfig.from_env`.
        """
        self.config = config or ClientConfig.from_env()
        self._client: Client | None = None

    @property
    def client(self) -> "Client":
        """Return a cached ``kfp.Client``, constructing it on first use."""
        if self._client is None:
            from kfp.client import Client

            logger.info("Connecting to KFP API server at %s", self.config.host)
            self._client = Client(host=self.config.host, namespace=self.config.namespace)
        return self._client

    @staticmethod
    def compile(pipeline_func: Callable[..., Any], package_path: str | Path) -> Path:
        """Compile a pipeline function to an IR YAML package.

        Args:
            pipeline_func: A ``@dsl.pipeline``-decorated function.
            package_path: Destination path for the compiled package.

        Returns:
            The path the package was written to.
        """
        from kfp import compiler

        package_path = Path(package_path)
        compiler.Compiler().compile(pipeline_func, str(package_path))
        logger.info("Compiled pipeline to %s", package_path)
        return package_path

    def submit(
        self,
        pipeline_func: Callable[..., Any],
        *,
        experiment_name: str = "Default",
        run_name: str | None = None,
        arguments: dict[str, Any] | None = None,
    ) -> str:
        """Submit a one-off run of ``pipeline_func``.

        Args:
            pipeline_func: A ``@dsl.pipeline``-decorated function.
            experiment_name: Experiment to group the run under.
            run_name: Optional human-readable run name.
            arguments: Pipeline parameter overrides.

        Returns:
            The identifier of the created run.
        """
        run = self.client.create_run_from_pipeline_func(
            pipeline_func,
            arguments=arguments or {},
            experiment_name=experiment_name,
            run_name=run_name,
        )
        logger.info("Submitted run %s", run.run_id)
        return run.run_id

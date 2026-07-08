"""Tests for the pipeline client wrapper (no cluster required)."""

from __future__ import annotations

from kfp_pipelines.client import DEFAULT_HOST, DEFAULT_NAMESPACE, ClientConfig, PipelineClient


def test_config_defaults() -> None:
    """A default config uses the documented host and namespace."""
    config = ClientConfig()
    assert config.host == DEFAULT_HOST
    assert config.namespace == DEFAULT_NAMESPACE


def test_config_from_env(monkeypatch) -> None:
    """Environment variables override the defaults."""
    monkeypatch.setenv("KFP_HOST", "http://ml-pipeline.kubeflow:8888")
    monkeypatch.setenv("KFP_NAMESPACE", "team-ml")
    config = ClientConfig.from_env()
    assert config.host == "http://ml-pipeline.kubeflow:8888"
    assert config.namespace == "team-ml"


def test_client_does_not_connect_on_construction() -> None:
    """Constructing the client must not create the underlying SDK client."""
    client = PipelineClient(ClientConfig(host="http://unused:8888"))
    assert client._client is None

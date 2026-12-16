"""Configuration and safety opt-in validation for the Kubernetes adapter."""

from __future__ import annotations

import os
from typing import List, Literal
from pydantic import BaseModel, Field


class KubernetesAdapterConfig(BaseModel):
    """Explicit opt-in configuration; simulation mode is always the default."""

    execution_mode: Literal["simulation", "kubernetes"] = "simulation"
    adapter_enabled: bool = False
    write_enabled: bool = False
    context: str = ""
    namespace: str = "prism-sfc-test"
    allowed_namespaces: List[str] = Field(default_factory=lambda: ["prism-sfc-test"])
    operation_timeout_s: float = 10.0
    readiness_timeout_s: float = 30.0
    polling_interval_s: float = 2.0
    exclude_control_plane: bool = True
    prometheus_endpoint: str = ""
    label_selector: str = "app.kubernetes.io/part-of=prism-sfc"

    @classmethod
    def from_env(cls, **overrides) -> "KubernetesAdapterConfig":
        mode = os.getenv("PRISM_EXECUTION_MODE", "simulation").strip().lower()
        if mode not in ("simulation", "kubernetes"):
            mode = "simulation"
        write_en = os.getenv("PRISM_K8S_WRITE_ENABLED", "false").strip().lower() == "true"
        ns = os.getenv("PRISM_K8S_NAMESPACE", "prism-sfc-test").strip()
        ctx = os.getenv("PRISM_K8S_CONTEXT", "").strip()
        return cls(
            execution_mode=mode,  # type: ignore[arg-type]
            adapter_enabled=(mode == "kubernetes"),
            write_enabled=write_en and (mode == "kubernetes"),
            context=ctx,
            namespace=ns,
            allowed_namespaces=[ns],
            **overrides,
        )

    def validate_for_write(self) -> tuple[bool, str]:
        if self.execution_mode != "kubernetes":
            return False, "execution_mode must be 'kubernetes' for real writes."
        if not self.adapter_enabled:
            return False, "adapter_enabled must be True."
        if not self.write_enabled:
            return False, "write_enabled must be explicitly enabled."
        if self.namespace not in self.allowed_namespaces:
            return False, f"Namespace '{self.namespace}' is not in allowed_namespaces."
        return True, "OK"

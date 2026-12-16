"""Official Kubernetes Python client wrapper with safe error handling."""

from __future__ import annotations

from typing import Optional, Tuple
from kubernetes import client, config as k8s_config
from kubernetes.client.rest import ApiException

from src.kubernetes_adapter.config import KubernetesAdapterConfig


class KubernetesClientWrapper:
    """Initializes CoreV1Api and AppsV1Api without exposing credentials."""

    def __init__(self, cfg: KubernetesAdapterConfig) -> None:
        self.cfg = cfg
        self.core_v1: Optional[client.CoreV1Api] = None
        self.apps_v1: Optional[client.AppsV1Api] = None
        self.connected: bool = False
        self.last_error: str = ""

    def connect(self) -> Tuple[bool, str]:
        if self.cfg.execution_mode != "kubernetes":
            return False, "Adapter is in simulation mode."
        try:
            if self.cfg.context:
                k8s_config.load_kube_config(context=self.cfg.context)
            else:
                try:
                    k8s_config.load_incluster_config()
                except k8s_config.ConfigException:
                    k8s_config.load_kube_config()
            self.core_v1 = client.CoreV1Api()
            self.apps_v1 = client.AppsV1Api()
            self.core_v1.get_api_resources(_request_timeout=self.cfg.operation_timeout_s)
            self.connected = True
            self.last_error = ""
            return True, "Connected to Kubernetes API."
        except (ApiException, Exception) as exc:
            self.connected = False
            self.last_error = f"Kubernetes connection failed: {type(exc).__name__}"
            return False, self.last_error

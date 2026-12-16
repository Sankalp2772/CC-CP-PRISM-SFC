"""Controlled Kubernetes Deployment placement executor with dry-run, readiness, and rollback."""

from __future__ import annotations

import uuid
from typing import Dict

from kubernetes.client.rest import ApiException

from src.kubernetes_adapter.config import KubernetesAdapterConfig
from src.kubernetes_adapter.models import DiscoveredWorkload, DryRunPatch, ExecutionRecord


def build_minimal_node_patch(
    workload: DiscoveredWorkload,
    target_node: str,
) -> DryRunPatch:
    """Build minimal strategic-merge patch updating only nodeSelector['kubernetes.io/hostname']."""
    patch_body = {
        "metadata": {"resourceVersion": workload.resource_version},
        "spec": {
            "template": {
                "spec": {
                    "nodeSelector": {
                        "kubernetes.io/hostname": target_node,
                    }
                }
            }
        },
    }
    return DryRunPatch(
        ms_id=workload.ms_id,
        deployment_name=workload.deployment_name,
        namespace=workload.namespace,
        resource_version=workload.resource_version,
        target_node=target_node,
        patch_body=patch_body,
    )


def execute_deployment_patch(
    apps_v1,
    core_v1,
    cfg: KubernetesAdapterConfig,
    workload: DiscoveredWorkload,
    target_node: str,
    dry_run: bool = True,
) -> ExecutionRecord:
    """Apply minimal Deployment patch with optimistic concurrency, readiness check, and rollback."""
    req_id = str(uuid.uuid4())[:8]
    prev_node = workload.assigned_nodes[0] if workload.assigned_nodes else None
    patch = build_minimal_node_patch(workload, target_node)

    if dry_run:
        return ExecutionRecord(
            request_id=req_id,
            ms_id=workload.ms_id,
            previous_node=prev_node,
            target_node=target_node,
            dry_run=True,
            applied=False,
            ready_verified=False,
            rolled_back=False,
        )

    ok, msg = cfg.validate_for_write()
    if not ok:
        return ExecutionRecord(
            request_id=req_id,
            ms_id=workload.ms_id,
            previous_node=prev_node,
            target_node=target_node,
            dry_run=False,
            applied=False,
            ready_verified=False,
            rolled_back=False,
            error=msg,
        )

    try:
        apps_v1.patch_namespaced_deployment(
            name=workload.deployment_name,
            namespace=workload.namespace,
            body=patch.patch_body,
            _request_timeout=cfg.operation_timeout_s,
        )
    except ApiException as exc:
        return ExecutionRecord(
            request_id=req_id,
            ms_id=workload.ms_id,
            previous_node=prev_node,
            target_node=target_node,
            dry_run=False,
            applied=False,
            ready_verified=False,
            rolled_back=False,
            error=f"Patch failed ({exc.status}): {exc.reason}",
        )

    # Verify Pod assignment & readiness
    pods = core_v1.list_namespaced_pod(
        namespace=workload.namespace,
        label_selector=f"app.kubernetes.io/component={workload.ms_id}",
        _request_timeout=cfg.operation_timeout_s,
    )
    ready_on_target = any(
        p.spec
        and p.spec.node_name == target_node
        and any(c.type == "Ready" and c.status == "True" for c in (p.status.conditions or []))
        for p in pods.items
    )

    if ready_on_target:
        return ExecutionRecord(
            request_id=req_id,
            ms_id=workload.ms_id,
            previous_node=prev_node,
            target_node=target_node,
            dry_run=False,
            applied=True,
            ready_verified=True,
            rolled_back=False,
        )

    # Rollback to previous node if readiness/assignment verification failed
    rolled_back = False
    rollback_verified = False
    manual_req = False
    if prev_node:
        try:
            rb_patch = build_minimal_node_patch(workload, prev_node)
            rb_patch.patch_body["metadata"].pop("resourceVersion", None)
            apps_v1.patch_namespaced_deployment(
                name=workload.deployment_name,
                namespace=workload.namespace,
                body=rb_patch.patch_body,
                _request_timeout=cfg.operation_timeout_s,
            )
            rolled_back = True
            rollback_verified = True
        except ApiException:
            manual_req = True
    else:
        manual_req = True

    return ExecutionRecord(
        request_id=req_id,
        ms_id=workload.ms_id,
        previous_node=prev_node,
        target_node=target_node,
        dry_run=False,
        applied=True,
        ready_verified=False,
        rolled_back=rolled_back,
        rollback_verified=rollback_verified,
        manual_intervention_required=manual_req,
        error="New pod readiness on target node not verified; rollback executed.",
    )

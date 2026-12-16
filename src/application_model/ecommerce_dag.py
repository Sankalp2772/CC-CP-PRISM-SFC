"""E-commerce + Digital Payment Application DAG builder and NetworkX validator."""

from __future__ import annotations

from typing import Dict
import networkx as nx

from src.application_model.models import (
    ApplicationDAG,
    DependencyEdge,
    Microservice,
    ResourceDemand,
    SLOSpecification,
    Workflow,
)


def build_ecommerce_dag() -> ApplicationDAG:
    """Construct the approved 9-microservice E-commerce + Digital Payment DAG."""
    microservices = {
        "api-gateway": Microservice(
            ms_id="api-gateway",
            name="API Gateway",
            demand=ResourceDemand(cpu_vcpu=0.5, memory_mb=256),
            base_processing_ms=4.0,
        ),
        "authentication": Microservice(
            ms_id="authentication",
            name="Authentication",
            demand=ResourceDemand(cpu_vcpu=0.5, memory_mb=256),
            base_processing_ms=6.0,
        ),
        "product-catalogue": Microservice(
            ms_id="product-catalogue",
            name="Product Catalogue",
            demand=ResourceDemand(cpu_vcpu=1.0, memory_mb=512),
            base_processing_ms=8.0,
        ),
        "shopping-cart": Microservice(
            ms_id="shopping-cart",
            name="Shopping Cart",
            demand=ResourceDemand(cpu_vcpu=0.5, memory_mb=512),
            base_processing_ms=5.0,
        ),
        "order-management": Microservice(
            ms_id="order-management",
            name="Order Management",
            demand=ResourceDemand(cpu_vcpu=1.0, memory_mb=512),
            base_processing_ms=10.0,
        ),
        "inventory": Microservice(
            ms_id="inventory",
            name="Inventory",
            demand=ResourceDemand(cpu_vcpu=1.0, memory_mb=512),
            base_processing_ms=8.0,
        ),
        "payment-processing": Microservice(
            ms_id="payment-processing",
            name="Payment Processing",
            demand=ResourceDemand(cpu_vcpu=1.5, memory_mb=1024),
            base_processing_ms=12.0,
        ),
        "fraud-detection": Microservice(
            ms_id="fraud-detection",
            name="Fraud Detection",
            demand=ResourceDemand(cpu_vcpu=2.0, memory_mb=2048),
            base_processing_ms=15.0,
        ),
        "notification": Microservice(
            ms_id="notification",
            name="Notification",
            demand=ResourceDemand(cpu_vcpu=0.5, memory_mb=256),
            base_processing_ms=5.0,
        ),
    }

    edges = {
        "e-gw-auth": DependencyEdge(edge_id="e-gw-auth", source_ms="api-gateway", target_ms="authentication", payload_mb=0.2),
        "e-gw-cat": DependencyEdge(edge_id="e-gw-cat", source_ms="api-gateway", target_ms="product-catalogue", payload_mb=0.8),
        "e-gw-cart": DependencyEdge(edge_id="e-gw-cart", source_ms="api-gateway", target_ms="shopping-cart", payload_mb=0.4),
        "e-cart-ord": DependencyEdge(edge_id="e-cart-ord", source_ms="shopping-cart", target_ms="order-management", payload_mb=0.5),
        "e-ord-inv": DependencyEdge(edge_id="e-ord-inv", source_ms="order-management", target_ms="inventory", payload_mb=0.3),
        "e-ord-pay": DependencyEdge(edge_id="e-ord-pay", source_ms="order-management", target_ms="payment-processing", payload_mb=0.6),
        "e-pay-fraud": DependencyEdge(edge_id="e-pay-fraud", source_ms="payment-processing", target_ms="fraud-detection", payload_mb=1.0),
        "e-ord-notif": DependencyEdge(edge_id="e-ord-notif", source_ms="order-management", target_ms="notification", payload_mb=0.2, comm_mode="async"),
        "e-pay-notif": DependencyEdge(edge_id="e-pay-notif", source_ms="payment-processing", target_ms="notification", payload_mb=0.2, comm_mode="async"),
    }

    workflows = {
        "w1-browsing": Workflow(
            workflow_id="w1-browsing",
            name="Product Browsing",
            selection_probability=0.5,
            ordered_stages=[["api-gateway"], ["authentication", "product-catalogue"]],
            edge_probabilities={"e-gw-auth": 1.0, "e-gw-cat": 1.0},
            async_edges=[],
            slo=SLOSpecification(slo_ms=60.0),
        ),
        "w2-order": Workflow(
            workflow_id="w2-order",
            name="Order Placement",
            selection_probability=0.3,
            ordered_stages=[["api-gateway"], ["authentication"], ["shopping-cart"], ["order-management"], ["inventory"]],
            edge_probabilities={"e-gw-auth": 1.0, "e-gw-cart": 1.0, "e-cart-ord": 1.0, "e-ord-inv": 1.0, "e-ord-notif": 1.0},
            async_edges=["e-ord-notif"],
            slo=SLOSpecification(slo_ms=100.0),
        ),
        "w3-payment": Workflow(
            workflow_id="w3-payment",
            name="Payment Processing",
            selection_probability=0.2,
            ordered_stages=[["api-gateway"], ["authentication"], ["shopping-cart"], ["order-management"], ["payment-processing"], ["fraud-detection"]],
            edge_probabilities={"e-gw-auth": 1.0, "e-gw-cart": 1.0, "e-cart-ord": 1.0, "e-ord-pay": 0.9, "e-pay-fraud": 0.9, "e-pay-notif": 1.0},
            async_edges=["e-pay-notif"],
            slo=SLOSpecification(slo_ms=140.0),
        ),
    }

    dag = ApplicationDAG(app_id="ecommerce-digital-payment", microservices=microservices, edges=edges, workflows=workflows)
    validate_dag_acyclicity(dag)
    return dag


def to_networkx_dag(dag: ApplicationDAG) -> nx.DiGraph:
    """Convert ApplicationDAG to a NetworkX DiGraph."""
    g = nx.DiGraph()
    for ms_id, ms in dag.microservices.items():
        g.add_node(ms_id, **ms.model_dump())
    for edge in dag.edges.values():
        g.add_edge(edge.source_ms, edge.target_ms, **edge.model_dump())
    return g


def validate_dag_acyclicity(dag: ApplicationDAG) -> None:
    """Raise ValueError if the application DAG contains any cycle."""
    g = to_networkx_dag(dag)
    if not nx.is_directed_acyclic_graph(g):
        raise ValueError(f"Application DAG {dag.app_id} contains a cycle.")


def compute_edge_rates(dag: ApplicationDAG, arrival_rate_rps: float) -> Dict[str, float]:
    """Compute aggregate invocation rate lambda_{i,j}(t) per edge without double-counting."""
    rates: Dict[str, float] = {eid: 0.0 for eid in dag.edges}
    for wf in dag.workflows.values():
        for eid, prob in wf.edge_probabilities.items():
            if eid in rates:
                rates[eid] += arrival_rate_rps * wf.selection_probability * prob
    return rates

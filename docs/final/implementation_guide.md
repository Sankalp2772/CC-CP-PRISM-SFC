# PRISM-SFC — Implementation Guide

## Key Entry Points
- **DAG:** `src/application_model/ecommerce_dag.py:build_ecommerce_dag()`
- **Infrastructure:** `src/infrastructure/cluster_manager.py:ClusterManager.from_yaml("configs/default_scenario.yaml")`
- **Heuristics:** `src/schedulers/registry.py:create_scheduler("B4")`
- **Feasibility & Repair:** `src/schedulers/pipeline.py:execute_with_feasibility_gate()`
- **RL:** `src/rl/training.py:train_mappo_smoke()`, `src/rl/centralized_training.py:train_centralized_ppo()`
- **Orchestrator:** `src/orchestration/orchestrator.py:IntegratedOrchestrator`
- **API & Dashboard:** `src/api/app.py:app`, `frontend/src/App.tsx`
- **Kubernetes Adapter:** `src/kubernetes_adapter/adapter.py:KubernetesAdapter`

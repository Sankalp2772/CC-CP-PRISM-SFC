# MAPPO Training Design (Phase 5.3)

**Note:** Final hyperparameters (learning rate, clip $\epsilon$, batch size, GAE $\lambda$) are deferred to Phase 5/6 tuning.

- **Experience Collection:** Agents interact with the `Gymnasium`-wrapped `SimPy` environment over training episodes, storing $(o_t, s_t^{\text{global}}, a_t, \log \pi(a_t|o_t), r_t, \text{done}_t)$.
- **Advantage Estimation:** Generalized Advantage Estimation (GAE) computed using the centralized critic $V_\phi(s_t^{\text{global}})$.
- **Policy Update:** Clipped PPO surrogate objective with entropy regularization to maintain exploration across valid masked actions.
- **Evaluation:** Periodically evaluated deterministically (greedy/argmax masked policy) on held-out validation episodes.

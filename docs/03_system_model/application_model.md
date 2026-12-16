# PRISM-SFC Application Model

**Phase:** Phase 3.1 — System Model Definition  
**Fixed Domain:** E-commerce + Digital Payment Ecosystem

---

## 1. Candidate Microservices

The application comprises **9 containerized microservices**, each deployed as a Kubernetes pod. Every microservice may participate in multiple workflows (shared services) and does **not** belong to a single linear chain.

| Microservice | Responsibility | Inputs | Outputs | Comm. Mode | Statefulness | Symbolic Resource Profile |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **API Gateway** | Ingress routing, request validation, rate limiting, response aggregation | External HTTP/gRPC requests | Routed internal requests, client responses | Sync | Stateless | Low–Moderate CPU ($c_1$), Low Mem ($m_1$) |
| **Authentication** | Token verification, session/identity validation | Auth headers / credentials | Auth token / verification status | Sync | Stateless *(Assumption: externalized session store)* | Low CPU ($c_2$), Low Mem ($m_2$) |
| **Product Catalogue** | Product metadata, pricing, and availability lookup | Product/category queries | Product details, prices | Sync | Stateless *(Assumption: read-replica/cache)* | Moderate CPU ($c_3$), Moderate Mem ($m_3$) |
| **Shopping Cart** | Cart item addition, removal, and state retrieval | User ID, item deltas | Cart contents | Sync | Stateful *(Assumption: treated as stateless-migratable via externalized state in initial model)* | Low CPU ($c_4$), Moderate Mem ($m_4$) |
| **Order Management** | Order creation, workflow coordination, state transitions | Cart/checkout payload | Order ID, order status | Sync (to Inventory/Payment), Async (to Notification) | Stateful *(Assumption: externalized DB for initial stateless pod migration)* | Moderate CPU ($c_5$), Moderate Mem ($m_5$) |
| **Inventory** | Stock reservation, deduction, and availability checks | SKU, quantity | Reservation confirmation / failure | Sync | Stateful *(Assumption: externalized DB)* | Moderate CPU ($c_6$), Moderate Mem ($m_6$) |
| **Payment Processing** | Payment authorization, gateway settlement | Order ID, payment token, amount | Payment status, transaction ID | Sync | Stateless *(Assumption: idempotent processor)* | Moderate–High CPU ($c_7$), Moderate Mem ($m_7$) |
| **Fraud Detection** | Real-time risk scoring and anomaly screening | Transaction + user context | Risk score, allow/block decision | Sync | Stateless *(model inference)* | High CPU ($c_8$), High Mem ($m_8$) |
| **Notification** | Asynchronous email/SMS/push order & payment alerts | Order/payment event | Delivery dispatch status | Async | Stateless | Low CPU ($c_9$), Low Mem ($m_9$) |

---

## 2. Shared Services and Conditional Branches

- **Shared Microservices:** `API Gateway` and `Authentication` are shared across all external workflows; `Inventory` and `Notification` are shared across order and payment paths.
- **Conditional Branches:**
  - `Order Management` invokes `Payment Processing` only if `Inventory` reservation succeeds.
  - `Payment Processing` invokes `Fraud Detection` synchronously for risk scoring; `Notification` is triggered asynchronously upon completion or failure.
  - `API Gateway` routes read-only browsing to `Product Catalogue` without invoking `Order Management` or `Payment Processing`.

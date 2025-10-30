# Paper Outline

1. **Introduction**
   - Problem, motivation, contributions
2. **Related Work**
   - Cloud scheduling, federated learning, MARL in systems
3. **System Model**
   - Regions/providers, queues, costs, carbon, SLOs
4. **Method**
   - Two-tier policy; regional PPO; FedAvg/FedProx
5. **Simulator & Integrations**
   - Synthetic env; K8s/OpenStack/Prometheus hooks (dry vs live)
6. **Experiments**
   - Benchmarks, baselines, ablations, metrics
7. **Results**
   - Learning curves, latency CDF, Pareto frontier (latency vs cost/carbon)
8. **Discussion & Limitations**
   - Non-iid loads, drift, security
9. **Conclusion**

See `docs/paper/checklist.md` for reproducibility requirements.

```mermaid
flowchart LR
  subgraph Region_A
    A1[Ingress LB Agent (PPO)] --> A2[Scheduler Agent (PPO)]
    A2 --> A3[Node Pools]
  end
  subgraph Region_B
    B1[Ingress LB Agent] --> B2[Scheduler Agent]
    B2 --> B3[Node Pools]
  end
  subgraph Region_C
    C1[Ingress LB Agent] --> C2[Scheduler Agent]
    C2 --> C3[Node Pools]
  end

  A1 <--FedAvg/FedProx--> B1
  B1 <--FedAvg/FedProx--> C1

  classDef fed fill:#eef,stroke:#66f,stroke-width:2px;
  class A1,B1,C1 fed
```

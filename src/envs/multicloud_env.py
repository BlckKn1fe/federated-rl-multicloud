from __future__ import annotations
import math, random
from dataclasses import dataclass, field
from typing import List, Tuple, Dict

@dataclass
class Task:
    kind: str
    size: float

@dataclass
class Node:
    service_rate: float
    queue: List[Task] = field(default_factory=list)

    def step(self):
        # Serve one task with probability related to service rate
        if self.queue and random.random() < min(1.0, self.service_rate/2.0):
            self.queue.pop(0)

@dataclass
class Region:
    nodes: List[Node]
    cost_per_task: float
    carbon_intensity: float  # gCO2/kWh (proxy)

class MultiCloudSim:
    def __init__(self, regions: int=3, nodes_per_region: int=6, task_mix=None, arrival_rate=2.0, service_rate=2.5):
        self.regions: List[Region] = []
        self.timestep = 0
        kinds = task_mix or ['cpu','io','net']
        for r in range(regions):
            nodes = [Node(service_rate=service_rate*(0.8+0.4*random.random())) for _ in range(nodes_per_region)]
            cost = 0.5 + 0.5*random.random()
            carbon = 200 + 200*random.random()
            self.regions.append(Region(nodes=nodes, cost_per_task=cost, carbon_intensity=carbon))
        self.arrival_rate = arrival_rate
        self.kinds = kinds

    def sample_tasks(self) -> List[Task]:
        # Poisson arrivals approximated by rounding a gamma draw
        n = max(0, int(random.gauss(self.arrival_rate, self.arrival_rate*0.3)))
        return [Task(kind=random.choice(self.kinds), size=1.0) for _ in range(n)]

    def observe(self) -> Dict:
        # basic observation: queue lengths & carbon/cost per region
        obs = {
            'queues': [[len(n.queue) for n in reg.nodes] for reg in self.regions],
            'region_cost': [reg.cost_per_task for reg in self.regions],
            'carbon': [reg.carbon_intensity for reg in self.regions],
        }
        return obs

    def step(self, assign: List[Tuple[int, int, Task]]):
        # assign: list of (region_idx, node_idx, task)
        latency = 0.0; violations = 0; cost = 0.0; carbon = 0.0; served = 0
        for (ri, ni, task) in assign:
            reg = self.regions[ri]; node = reg.nodes[ni]
            node.queue.append(task)
            cost += reg.cost_per_task
            carbon += reg.carbon_intensity*0.001
        # progress queues
        for reg in self.regions:
            for n in reg.nodes:
                q_before = len(n.queue)
                n.step()
                q_after = len(n.queue)
                served += max(0, q_before - q_after)
                latency += q_after  # proxy: queue length ~ latency
                if q_after > 5: violations += (q_after-5)
        self.timestep += 1
        return dict(latency=latency, violations=violations, cost=cost, carbon=carbon, served=served)

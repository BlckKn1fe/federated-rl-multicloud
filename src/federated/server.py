from __future__ import annotations
import torch
from typing import List, Dict

def fedavg(state_dicts: List[Dict[str, torch.Tensor]]) -> Dict[str, torch.Tensor]:
    avg = {}
    for k in state_dicts[0].keys():
        avg[k] = sum(sd[k] for sd in state_dicts)/len(state_dicts)
    return avg

def fedprox(state_dicts: List[Dict[str, torch.Tensor]], global_state: Dict[str, torch.Tensor], mu: float):
    # Simple proximal: shrink local weights toward global
    prox = {}
    for k in state_dicts[0].keys():
        m = sum(sd[k] for sd in state_dicts)/len(state_dicts)
        prox[k] = (1-mu)*m + mu*global_state[k]
    return prox

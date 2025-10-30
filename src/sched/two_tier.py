from __future__ import annotations
import numpy as np

class TwoTierPolicy:
    """Simple heuristic wrapper for demo:
    - Tier 1: choose region with min avg queue
    - Tier 2: choose node with min queue within region
    In practice this is controlled by RL; here we expose a basic mapping function
    that RL can modify via action logits over (region,node) pairs.
    """
    @staticmethod
    def choose(assignable, obs):
        # assignable: list of (region_idx, node_idx)
        # obs['queues'][ri][ni] -> length
        best = None; best_q = 1e9
        for (ri, ni) in assignable:
            q = obs['queues'][ri][ni]
            if q < best_q:
                best_q = q; best = (ri, ni)
        return best

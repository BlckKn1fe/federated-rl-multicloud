from __future__ import annotations
import torch, torch.nn.functional as F
import numpy as np
from typing import Dict, Tuple
from .server import fedavg, fedprox
from src.models.policy import MLPPolicy
from src.rl.ppo import PPO, PPOConfig

class ClientAgent:
    def __init__(self, obs_dim: int, act_dim: int, cfg: dict):
        self.model = MLPPolicy(obs_dim, act_dim)
        self.ppo = PPO(self.model, PPOConfig(lr=cfg['rl']['lr'], clip=cfg['rl']['clip'],
                                             epochs=cfg['rl']['epochs'], gamma=cfg['rl']['gamma'], lam=cfg['rl']['lam']))

    def act(self, obs: np.ndarray):
        x = torch.tensor(obs, dtype=torch.float32)
        logits, v = self.model(x)
        dist = torch.distributions.Categorical(logits=logits)
        a = dist.sample()
        return a.item(), dist.log_prob(a).detach(), v.detach()

    def get_weights(self):
        return {k: v.detach().clone() for k,v in self.model.state_dict().items()}

    def set_weights(self, weights):
        self.model.load_state_dict(weights)

def aggregate(weights_list, algo='fedavg', mu=0.01, global_state=None):
    if algo == 'fedprox' and global_state is not None:
        return fedprox(weights_list, global_state, mu)
    return fedavg(weights_list)

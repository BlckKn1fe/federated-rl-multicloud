import torch, torch.nn as nn, torch.optim as optim
from dataclasses import dataclass

@dataclass
class PPOConfig:
    lr: float = 3e-4
    clip: float = 0.2
    epochs: int = 3
    gamma: float = 0.99
    lam: float = 0.95

class PPO:
    def __init__(self, model: nn.Module, cfg: PPOConfig):
        self.model = model
        self.cfg = cfg
        self.opt = optim.Adam(self.model.parameters(), lr=cfg.lr)

    def update(self, obs, acts, adv, old_logp, ret):
        for _ in range(self.cfg.epochs):
            logits, v = self.model(obs)
            dist = torch.distributions.Categorical(logits=logits)
            logp = dist.log_prob(acts)
            ratio = torch.exp(logp - old_logp)
            clip_adv = torch.clamp(ratio, 1-self.cfg.clip, 1+self.cfg.clip)*adv
            pi_loss = -(torch.min(ratio*adv, clip_adv)).mean()
            v_loss = ((ret - v.squeeze())**2).mean()
            loss = pi_loss + 0.5*v_loss
            self.opt.zero_grad(); loss.backward(); self.opt.step()
        return dict(loss=float(loss.detach().cpu()))

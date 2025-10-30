import argparse, os, time, random
import numpy as np, pandas as pd, torch
from pathlib import Path
from src.tools.io import load_yaml, ensure_dir, save_json, csv_writer
from src.tools.seed import set_seed
from src.envs.multicloud_env import MultiCloudSim, Task
from src.federated.client import ClientAgent, aggregate
from src.sched.two_tier import TwoTierPolicy

def flatten_obs(obs):
    # queues flattened + cost + carbon
    q = [x for reg in obs['queues'] for x in reg]
    return np.array(q + obs['region_cost'] + obs['carbon'], dtype=np.float32)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--config', required=True)
    args = ap.parse_args()
    cfg = load_yaml(args.config)

    set_seed(cfg.get('seed', 42))
    out = Path(cfg['output_dir']); ensure_dir(out)
    save_json(out/'config_resolved.json', cfg)

    sim = MultiCloudSim(regions=cfg['regions'], nodes_per_region=cfg['nodes_per_region'],
                        arrival_rate=cfg['tasks']['arrival_rate'], service_rate=cfg['tasks']['service_rate'],
                        task_mix=cfg['tasks']['mix'])

    obs0 = sim.observe()
    obs_dim = len([x for reg in obs0['queues'] for x in reg]) + len(obs0['region_cost']) + len(obs0['carbon'])
    act_dim = cfg['regions']*cfg['nodes_per_region']

    clients = [ClientAgent(obs_dim, act_dim, cfg) for _ in range(cfg['regions'])]
    global_state = clients[0].get_weights()

    rows = []
    timesteps = cfg['timesteps']
    rounds = cfg['federation']['rounds']
    per_round = timesteps // rounds

    for rnd in range(rounds):
        # broadcast global weights
        for c in clients:
            c.set_weights(global_state)

        # local updates
        weights_list = []
        for ridx, c in enumerate(clients):
            obs = flatten_obs(sim.observe())
            obs_t = torch.tensor(obs).unsqueeze(0)
            logits, v = c.model(obs_t)
            dist = torch.distributions.Categorical(logits=logits)
            act = dist.sample()
            logp = dist.log_prob(act).squeeze().detach()
            # decode action into (region,node)
            a = int(act.item())
            region = a // cfg['nodes_per_region']
            node = a % cfg['nodes_per_region']

            tasks = sim.sample_tasks()
            assign = []
            for t in tasks:
                # demo: send all tasks to chosen (region,node)
                assign.append((region, node, Task(kind=t.kind, size=t.size)))

            metrics = sim.step(assign)
            reward = -( cfg['reward']['latency_weight']*metrics['latency']
                      + cfg['reward']['slo_violation_weight']*metrics['violations']
                      + cfg['reward']['cost_weight']*metrics['cost']
                      + cfg['reward']['carbon_weight']*metrics['carbon'] )

            ret = torch.tensor([reward], dtype=torch.float32)
            adv = ret - v.detach().squeeze()
            c.ppo.update(obs_t, torch.tensor([a]), adv.unsqueeze(0), logp.unsqueeze(0), ret)

            weights_list.append(c.get_weights())

            rows.append(dict(
                round=rnd, timestep=sim.timestep, region_choice=region, node_choice=node,
                reward=float(ret.item()), latency_ms=float(metrics['latency']*10),  # scaled proxy
                violations=int(metrics['violations']), cost=float(metrics['cost']), carbon=float(metrics['carbon']),
            ))

        # aggregate
        global_state = aggregate(weights_list, algo=cfg['federation']['algorithm'],
                                 mu=cfg['federation'].get('mu',0.01), global_state=global_state)

    csv_writer(str(out/'metrics.csv'), rows)
    print(f"Saved results to {out}")

if __name__ == '__main__':
    main()

from src.envs.multicloud_env import MultiCloudSim, Task

def test_sim_step():
    sim = MultiCloudSim(regions=2, nodes_per_region=3)
    tasks = [Task(kind='cpu', size=1.0) for _ in range(3)]
    assign = [(0,0,t) for t in tasks]
    m = sim.step(assign)
    assert 'latency' in m and 'violations' in m

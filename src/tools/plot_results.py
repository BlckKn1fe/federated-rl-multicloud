import argparse, pandas as pd, matplotlib.pyplot as plt
from pathlib import Path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True, help='metrics.csv path')
    ap.add_argument('--out', required=True, help='output dir for plots')
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(args.input)
    # Learning curve
    plt.figure()
    df.groupby('timestep')['reward'].mean().plot(title='Average Reward')
    plt.savefig(out / 'reward_curve.png', bbox_inches='tight')
    # Latency curve
    plt.figure()
    df.groupby('timestep')['latency_ms'].mean().plot(title='Average Latency (ms)')
    plt.savefig(out / 'latency_curve.png', bbox_inches='tight')

if __name__ == '__main__':
    main()

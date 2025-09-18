
import argparse, os, pandas as pd
from viz.plotting import plot_signal, plot_confidence

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--signals", default="data/signals/signals.parquet")
    ap.add_argument("--out", default="viz_outputs")
    args = ap.parse_args()

    sig = pd.read_parquet(args.signals)
    p1 = plot_signal(sig, args.out)
    p2 = plot_confidence(sig, args.out)
    print(f"[viz] Wrote plots: {p1}, {p2}")

if __name__ == "__main__":
    main()

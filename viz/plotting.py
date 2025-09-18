
import pandas as pd
import matplotlib.pyplot as plt
import os

def reservoir_sample_parquet(parquet_path: str, k: int = 20000) -> pd.DataFrame:
    # Memory-efficient sampling across row groups
    it = pd.read_parquet(parquet_path, chunksize=50000) if hasattr(pd, "read_parquet") else [pd.read_parquet(parquet_path)]
    sample = []
    n = 0
    for chunk in it:
        for _, row in chunk.iterrows():
            n += 1
            if len(sample) < k:
                sample.append(row)
            else:
                j = int(__import__("random").random() * n)
                if j < k:
                    sample[j] = row
    return pd.DataFrame(sample)

def plot_signal(df: pd.DataFrame, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    plt.figure()
    df = df.sort_values("ts_hour")
    plt.plot(df["ts_hour"], df["signal"])
    plt.title("Composite Market Signal (Hourly)")
    plt.xlabel("Time")
    plt.ylabel("Signal (z-agg)")
    fp = os.path.join(out_dir, "signal.png")
    plt.tight_layout()
    plt.savefig(fp, dpi=120)
    return fp

def plot_confidence(df: pd.DataFrame, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    plt.figure()
    df = df.sort_values("ts_hour")
    plt.plot(df["ts_hour"], df["confidence"])
    plt.title("Signal Confidence (Bootstrap Precision, Higher=Better)")
    plt.xlabel("Time")
    plt.ylabel("Confidence")
    fp = os.path.join(out_dir, "confidence.png")
    plt.tight_layout()
    plt.savefig(fp, dpi=120)
    return fp

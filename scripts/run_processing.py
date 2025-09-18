
import argparse, os, glob, pandas as pd
from analysis.features import build_features
from analysis.signals import composite_signal
from pipeline.storage import dedup_df

def load_raw(raw_dir: str) -> pd.DataFrame:
    files = glob.glob(os.path.join(raw_dir, "**/*.parquet"), recursive=True)
    if not files:
        raise SystemExit(f"No parquet found under {raw_dir}")
    df = pd.concat([pd.read_parquet(p) for p in files], ignore_index=True)
    df = dedup_df(df, "dedup_key")
    return df

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="ind", default="data/raw")
    ap.add_argument("--parquet", default="data/parquet")
    ap.add_argument("--features", default="data/features")
    ap.add_argument("--signals", default="data/signals")
    args = ap.parse_args()

    os.makedirs(args.parquet, exist_ok=True)
    os.makedirs(args.features, exist_ok=True)
    os.makedirs(args.signals, exist_ok=True)

    raw = load_raw(args.ind)
    dense, X, vec = build_features(raw)

    # Save dense features and vectorizer
    dense_path = os.path.join(args.features, "dense_features.parquet")
    dense.to_parquet(dense_path, index=False)

    import pickle
    with open(os.path.join(args.features, "tfidf.pkl"), "wb") as f:
        pickle.dump({"vocab": vec.vocabulary_, "idf": vec.idf_.tolist()}, f)

    # Save cleaned, deduped tweets
    raw.to_parquet(os.path.join(args.parquet, "tweets.parquet"), index=False)

    # Signals
    sig_df = composite_signal(dense)
    sig_path = os.path.join(args.signals, "signals.parquet")
    sig_df.to_parquet(sig_path, index=False)

    print(f"[processing] Saved dense features → {dense_path}")
    print(f"[processing] Saved signals → {sig_path}")

if __name__ == "__main__":
    main()

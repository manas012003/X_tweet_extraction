
import argparse, yaml, asyncio, pandas as pd, os, sys, time
from collectors.x_snscrape import collect_snscrape
from collectors.x_nitter_async import collect_nitter
from pipeline.storage import tweets_to_df, write_parquet_partitioned, dedup_df

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cfg", default="configs/sources.yaml")
    ap.add_argument("--hours", type=int, default=24)
    ap.add_argument("--target", type=int, default=2200)
    ap.add_argument("--out", default="data/raw")
    args = ap.parse_args()

    with open(args.cfg) as f:
        cfg = yaml.safe_load(f)
    hashtags = cfg["hashtags"]
    suffix = cfg.get("query_suffix","")
    inst = cfg.get("nitter_instances", [])

    os.makedirs(args.out, exist_ok=True)

    # 1) Try snscrape
    rows = list(collect_snscrape(hashtags, hours=args.hours, limit=args.target*2, query_suffix=suffix))

    # Fallback if needed (dedup and count)
    df = tweets_to_df(rows)
    df["dedup_key"] = df["dedup_key"].astype(str)
    df = dedup_df(df, "dedup_key")

    if len(df) < args.target and inst:
        need = args.target - len(df)
        print(f"[pipeline] snscrape yielded {len(df)}, fetching ~{need} more via Nitter...", file=sys.stderr)
        more = asyncio.run(collect_nitter(inst, hashtags, hours=args.hours, limit=need*2))
        df2 = tweets_to_df(more)
        df2["dedup_key"] = df2["dedup_key"].astype(str)
        df2 = dedup_df(df2, "dedup_key")
        df = pd.concat([df, df2], ignore_index=True).drop_duplicates(subset=["dedup_key"])

    # Save raw parquet (partitioned) for traceability
    out_dir = write_parquet_partitioned(df, args.out, partition_cols=("date","hour"))
    print(f"[pipeline] Collected {len(df)} unique tweets. Written partitioned parquet to {out_dir}")

if __name__ == "__main__":
    main()

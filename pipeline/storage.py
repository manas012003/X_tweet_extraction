
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from datetime import timezone
from typing import Iterable, Dict
import os

def tweets_to_df(tweets: Iterable[dict]) -> pd.DataFrame:
    df = pd.DataFrame(tweets)
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
        df["date"] = df["timestamp"].dt.date.astype(str)
        df["hour"] = df["timestamp"].dt.hour.astype(int)
    return df

def write_parquet_partitioned(df: pd.DataFrame, out_dir: str, partition_cols=('date','hour')) -> str:
    os.makedirs(out_dir, exist_ok=True)
    table = pa.Table.from_pandas(df, preserve_index=False)
    pq.write_to_dataset(table, root_path=out_dir, partition_cols=list(partition_cols))
    return out_dir

def dedup_df(df: pd.DataFrame, key_col: str = "dedup_key") -> pd.DataFrame:
    if key_col not in df.columns:
        raise ValueError(f"Missing dedup key column: {key_col}")
    return df.sort_values("timestamp").drop_duplicates(subset=[key_col], keep="last")

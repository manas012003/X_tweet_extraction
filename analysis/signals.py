
import pandas as pd
import numpy as np
from typing import Tuple

def composite_signal(feat_df: pd.DataFrame) -> pd.DataFrame:
    # z-score each numeric feature robustly
    def z(s: pd.Series) -> pd.Series:
        m = s.mean()
        sd = s.std(ddof=1) if s.std(ddof=1) > 1e-9 else 1.0
        return (s - m) / sd

    z_sent = z(feat_df["sentiment"])
    z_eng = z(feat_df[["eng_like","eng_rt","eng_reply"]].sum(axis=1))
    z_hash = z(feat_df["hashtag_ct"])

    # weight scheme (can be tuned)
    sig = 0.5*z_sent + 0.4*z_eng + 0.1*z_hash

    # bootstrap confidence over rolling windows
    ts = feat_df["timestamp"]
    df = feat_df.copy()
    df["signal"] = sig
    df = df.sort_values("timestamp")

    # rolling 1-hour windows with bootstrap resampling
    out_rows = []
    grouped = df.set_index("timestamp").groupby(pd.Grouper(freq="1H"))
    for gtime, gdf in grouped:
        if len(gdf) == 0:
            continue
        arr = gdf["signal"].to_numpy()
        if len(arr) < 5:
            conf = 0.4  # low data
            agg = arr.mean()
        else:
            rng = np.random.default_rng(42)
            boots = [rng.choice(arr, size=len(arr), replace=True).mean() for _ in range(200)]
            conf = 1.0 / (np.std(boots) + 1e-6)
            agg = np.mean(boots)
        out_rows.append({"ts_hour": gtime, "signal": float(agg), "confidence": float(conf)})
    return pd.DataFrame(out_rows)

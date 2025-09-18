
import pandas as pd
from pipeline.storage import dedup_df

def test_dedup():
    df = pd.DataFrame([
        {"dedup_key":"k1","timestamp":"2025-01-01","x":1},
        {"dedup_key":"k1","timestamp":"2025-01-02","x":2},
        {"dedup_key":"k2","timestamp":"2025-01-01","x":3},
    ])
    out = dedup_df(df, "dedup_key")
    assert len(out) == 2
    assert out.sort_values("timestamp").iloc[-1]["x"] == 2

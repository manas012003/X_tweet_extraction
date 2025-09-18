
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from nltk.sentiment import SentimentIntensityAnalyzer
import nltk, re, math, os

_fin_words = set([
    "nifty","sensex","banknifty","intraday","bull","bear","breakout","support","resistance",
    "rbi","inflation","gdp","earnings","quarter","result","buy","sell","long","short","stoploss"
])

def ensure_nltk():
    try:
        nltk.data.find("sentiment/vader_lexicon.zip")
    except LookupError:
        nltk.download("vader_lexicon")

def build_features(df: pd.DataFrame, max_features: int = 5000) -> pd.DataFrame:
    texts = df["content"].fillna("").astype(str).tolist()
    # TF-IDF
    vec = TfidfVectorizer(max_features=max_features, ngram_range=(1,2), min_df=2)
    X = vec.fit_transform(texts)

    # Sentiment (finance-weighted VADER: boost words in fin list)
    ensure_nltk()
    sia = SentimentIntensityAnalyzer()
    def fin_sent(s):
        base = sia.polarity_scores(s)["compound"]
        boost = sum(1 for w in re.findall(r"[a-z]+", s.lower()) if w in _fin_words)
        return base + 0.02 * boost

    sent = df["content"].astype(str).map(fin_sent).to_numpy()

    # Engagement features (log-scaled)
    e1 = np.log1p(df["like_count"].fillna(0).to_numpy())
    e2 = np.log1p(df["retweet_count"].fillna(0).to_numpy())
    e3 = np.log1p(df["reply_count"].fillna(0).to_numpy())

    # Hashtag density
    hlen = df["hashtags"].map(lambda x: len(x) if isinstance(x, list) else 0).to_numpy()

    # Combine to dense frame
    dense = pd.DataFrame({
        "id": df["id"].astype(str),
        "timestamp": pd.to_datetime(df["timestamp"], utc=True),
        "sentiment": sent,
        "eng_like": e1, "eng_rt": e2, "eng_reply": e3,
        "hashtag_ct": hlen
    })
    # Compactly store TF-IDF as parquet separately (sparse not directly storable)
    return dense, X, vec

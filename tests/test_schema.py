
from pipeline.schemas import Tweet
from datetime import datetime, timezone

def test_tweet_key():
    t = Tweet(id="1", username="a", timestamp=datetime.now(timezone.utc), content="hi")
    assert len(t.dedup_key()) == 64

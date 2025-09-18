
from pipeline.clean import normalize_text, extract_entities, strip_emojis

def test_normalize():
    s = "Hello https://example.com  World"
    assert normalize_text(s) == "Hello World"

def test_entities():
    s = "Hey @User check #NIFTY50 and #Sensex"
    mentions, tags = extract_entities(s)
    assert mentions == ["user"]
    assert set(tags) == {"nifty50","sensex"}

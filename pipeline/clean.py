
import re
import html
from typing import List, Tuple

URL_RE = re.compile(r"https?://\S+")
MENTION_RE = re.compile(r"(?<=^|[^@\w])@([A-Za-z0-9_]{1,15})")
HASHTAG_RE = re.compile(r"(?<=^|[^#\w])#(\w{1,50})")

EMOJI_RE = re.compile(
    "["
    "\U0001F600-\U0001F64F"  # emoticons
    "\U0001F300-\U0001F5FF"  # symbols & pictographs
    "\U0001F680-\U0001F6FF"  # transport & map symbols
    "\U0001F1E0-\U0001F1FF"  # flags (iOS)
    "]+", flags=re.UNICODE
)

def normalize_text(text: str) -> str:
    text = html.unescape(text or "")
    text = URL_RE.sub(" ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def extract_entities(text: str) -> Tuple[List[str], List[str]]:
    mentions = [m.group(1).lower() for m in MENTION_RE.finditer(text)]
    hashtags = [h.group(1).lower() for h in HASHTAG_RE.finditer(text)]
    return mentions, hashtags

def strip_emojis(text: str) -> str:
    return EMOJI_RE.sub("", text)


import subprocess, sys, json, shlex, datetime, re, time, random
from typing import Iterable, Dict
from pipeline.clean import normalize_text, extract_entities, strip_emojis

def _build_query(hashtags, hours, query_suffix):
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=hours)).strftime("%Y-%m-%d")
    tags = " OR ".join([f"#{h}" for h in hashtags])
    q = f"({tags}) {query_suffix} since:{since}"
    return q

def collect_snscrape(hashtags, hours=24, limit=2500, query_suffix="lang:en OR lang:hi -filter:replies") -> Iterable[Dict]:
    query = _build_query(hashtags, hours, query_suffix)
    cmd = f"python -m snscrape --jsonl twitter-search {shlex.quote(query)}"
    proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    count = 0
    for line in proc.stdout:
        try:
            row = json.loads(line)
        except Exception:
            continue
        content_raw = row.get("rawContent") or row.get("content") or ""
        content_norm = normalize_text(content_raw)
        mentions, hashtags_found = extract_entities(content_raw)
        yield {
            "id": row.get("id"),
            "username": row.get("user", {}).get("username") if isinstance(row.get("user"), dict) else None,
            "display_name": row.get("user", {}).get("displayname") if isinstance(row.get("user"), dict) else None,
            "timestamp": row.get("date"),
            "content": content_norm,
            "mentions": mentions,
            "hashtags": sorted(set([h.lower() for h in hashtags_found])),
            "like_count": row.get("likeCount", 0),
            "retweet_count": row.get("retweetCount", 0),
            "reply_count": row.get("replyCount", 0),
            "quote_count": row.get("quoteCount", 0),
            "lang": row.get("lang"),
            "source": "snscrape",
            "dedup_key": f"{row.get('id')}|{content_norm.strip()}"
        }
        count += 1
        if count >= limit:
            break
    proc.terminate()

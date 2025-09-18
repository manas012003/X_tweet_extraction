
import asyncio, random, time, re, datetime
from typing import Iterable, Dict, List
from aiohttp import ClientSession, TCPConnector
from bs4 import BeautifulSoup
from pipeline.clean import normalize_text, extract_entities

TWEET_SEL = "div.timeline > div.timeline-item"

def _build_urls(instances: List[str], hashtags: List[str], hours: int):
    since = (datetime.datetime.utcnow() - datetime.timedelta(hours=hours)).strftime("%Y-%m-%d")
    for inst in instances:
        for h in hashtags:
            yield f"{inst}/search?f=tweets&q=%23{h}+since%3A{since}&s=latest"

async def _fetch(session: ClientSession, url: str) -> str:
    async with session.get(url, timeout=20) as resp:
        resp.raise_for_status()
        return await resp.text()

def _parse(html_text: str) -> List[Dict]:
    soup = BeautifulSoup(html_text, "html.parser")
    out = []
    for item in soup.select(TWEET_SEL):
        try:
            content = item.select_one(".tweet-content").get_text(" ", strip=True)
            username = item.select_one(".username").get_text(strip=True).lstrip("@")
            disp = item.select_one(".fullname").get_text(strip=True) if item.select_one(".fullname") else None
            link = item.select_one("a.tweet-date")["href"]
            tweet_id = link.split("/")[-1]
            ts = item.select_one("a.tweet-date")["title"]
            norm = normalize_text(content)
            mentions, tags = extract_entities(content)
            likes = int(item.select_one(".icon-heart+span").get_text(strip=True) or 0) if item.select_one(".icon-heart+span") else 0
            rts = int(item.select_one(".icon-retweet+span").get_text(strip=True) or 0) if item.select_one(".icon-retweet+span") else 0
            replies = int(item.select_one(".icon-comment+span").get_text(strip=True) or 0) if item.select_one(".icon-comment+span") else 0

            out.append({
                "id": tweet_id,
                "username": username,
                "display_name": disp,
                "timestamp": ts,
                "content": norm,
                "mentions": mentions,
                "hashtags": sorted(set([t.lower() for t in tags])),
                "like_count": likes,
                "retweet_count": rts,
                "reply_count": replies,
                "quote_count": 0,
                "lang": None,
                "source": "nitter",
                "dedup_key": f"{tweet_id}|{norm.strip()}"
            })
        except Exception:
            continue
    return out

async def collect_nitter(instances: List[str], hashtags: List[str], hours: int = 24, limit: int = 2500, concurrency: int = 5) -> List[Dict]:
    headers = {"User-Agent": random.choice([
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.4 Safari/605.1.15",
    ])}
    urls = list(_build_urls(instances, hashtags, hours))
    random.shuffle(urls)
    results: List[Dict] = []
    connector = TCPConnector(limit=concurrency, ssl=False)
    async with ClientSession(headers=headers, connector=connector) as session:
        sem = asyncio.Semaphore(concurrency)
        async def bound(url):
            async with sem:
                try:
                    html = await _fetch(session, url)
                    results.extend(await _parse(html))
                except Exception:
                    pass
        await asyncio.gather(*(bound(u) for u in urls))
    # Truncate to limit
    return results[:limit]

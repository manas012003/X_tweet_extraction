
# Optional: requires `pip install playwright && playwright install`
# This is a stub showing how to scroll and extract from x.com search
# Run with: python scripts/collector_playwright.py --query "#nifty50"
import asyncio, argparse, time, json
from playwright.async_api import async_playwright

async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", required=True)
    ap.add_argument("--limit", type=int, default=500)
    args = ap.parse_args()
    q = f"https://x.com/search?q={args.query}&src=typed_query&f=live"
    async with async_playwright() as pw:
        browser = await pw.firefox.launch(headless=True)
        ctx = await browser.new_context()
        page = await ctx.new_page()
        await page.goto(q, wait_until="domcontentloaded")
        data = set()
        last_h = 0
        while len(data) < args.limit:
            await page.mouse.wheel(0, 2000)
            await page.wait_for_timeout(800)
            cards = page.locator("article")
            n = await cards.count()
            for i in range(n):
                try:
                    tw = await cards.nth(i).get_attribute("data-testid")
                    if not tw: continue
                    tid = await cards.nth(i).get_by_role("link").nth(0).get_attribute("href")
                    if tid:
                        data.add(tid)
                except Exception:
                    pass
            h = await page.evaluate("() => document.body.scrollHeight")
            if h == last_h: break
            last_h = h
        print(json.dumps(sorted(list(data))[:args.limit]))
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())

#!/usr/bin/env python3
"""All US-listed stocks in one go: price, % change, volume, market cap, sector (Nasdaq's public screener).
Writes data/screener.json.gz (latest, full rows) and data/history/screener-<session>.json.gz ({sym:[price,pct,vol]}).
The screener carries no date, so the session is found by matching a few prices against Finnhub quotes."""
import gzip, json, os, sys, time, urllib.request
from collections import Counter
from datetime import date, datetime, timedelta, timezone

URL = "https://api.nasdaq.com/api/screener/stocks?tableonly=true&limit=25&offset=0&exchange={ex}&download=true"
HEAD = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9"}
PROBE = ["AAPL", "MSFT", "NVDA", "AMZN", "JPM", "XOM", "WMT", "KO", "PG", "CAT", "HD", "MRK"]

def get(url, head, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            print("tekrar", k, type(e).__name__, str(e)[:80], file=sys.stderr); time.sleep(10 * (k + 1))
    return None

def num(s):
    try: return float(str(s).replace("$", "").replace(",", "").replace("%", ""))
    except ValueError: return None

def fetch():
    rows = {}
    for ex in ("NASDAQ", "NYSE", "AMEX"):
        d = get(URL.format(ex=ex), HEAD)
        got = ((d or {}).get("data") or {}).get("rows") or []
        print(ex, len(got))
        for r in got:
            s, p = r["symbol"].strip(), num(r.get("lastsale"))
            if not p: continue
            rows[s] = [p, num(r.get("pctchange")), num(r.get("volume")), num(r.get("marketCap")) or 0,
                       (r.get("sector") or "").strip(), (r.get("industry") or "").strip(), (r.get("name") or "").strip(), ex.lower(), (r.get("country") or "").strip()]
    return rows

def session(rows, key):
    """Which close do these prices belong to? Compare with Finnhub's current and previous close."""
    votes = Counter()
    for s in PROBE:
        q = get(f"https://finnhub.io/api/v1/quote?symbol={s}&token={key}", {"User-Agent": "hisse-veri"}, 2) if key else None
        time.sleep(1.1)
        if not q or not q.get("c") or s not in rows: continue
        day = datetime.fromtimestamp(q["t"], timezone.utc).date()
        p = rows[s][0]
        if abs(p - q["c"]) <= abs(p - (q.get("pc") or 0)): votes[day] += 1
        else:
            prev = day - timedelta(days=1)
            while prev.weekday() > 4: prev -= timedelta(days=1)
            votes[prev] += 1
    print("oturum oylari", {str(k): v for k, v in votes.items()})
    if not votes: return None
    d, n = votes.most_common(1)[0]
    return d if n >= 0.6 * sum(votes.values()) else None

def main():
    rows = fetch()
    if len(rows) < 4000: sys.exit(f"screener bos ya da eksik: {len(rows)}")
    d = session(rows, os.environ.get("FINNHUB_KEY", "").strip())
    if d is None: sys.exit("oturum tarihi belirlenemedi")
    now = datetime.now(timezone.utc)
    if d == now.date() and now.hour < 21 and not os.environ.get("ALLOW_INTRADAY"):
        print("seans suruyor, gun ici fiyat yazilmadi"); return
    os.makedirs("data/history", exist_ok=True)
    put = lambda f, o: gzip.GzipFile(f, "wb", 9, mtime=0).write(json.dumps(o, separators=(",", ":")).encode())
    f = f"data/history/screener-{d}.json.gz"
    put("data/screener.json.gz", {"session": str(d), "fetched": now.isoformat(timespec="seconds"), "items": rows})
    put(f, {"session": str(d), "items": {s: r[:3] for s, r in rows.items()}})
    print("yazildi", f, len(rows))

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Point-in-time fundamentals from SEC EDGAR (companyfacts.zip): every value keeps the date it was first filed.
Output: sec_out/facts.json.gz  {ticker:{cik,name,f:{tag:[[start,end,val,filed],...]}}}"""
import gzip, json, os, urllib.request, zipfile
UA = {"User-Agent": "hisse-veri research onlyshallow-lgtm@users.noreply.github.com", "Accept-Encoding": "identity"}
TAGS = ["RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "Revenues", "SalesRevenueNet",
        "RevenuesNetOfInterestExpense", "NetIncomeLoss", "EarningsPerShareDiluted", "GrossProfit", "OperatingIncomeLoss", "CostOfRevenue", "CostOfGoodsAndServicesSold",
        "NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations", "PaymentsToAcquirePropertyPlantAndEquipment",
        "Assets", "StockholdersEquity", "LongTermDebt", "LongTermDebtNoncurrent", "WeightedAverageNumberOfDilutedSharesOutstanding"]

def grab(url, out):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600) as r, open(out, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b: break
            f.write(b)
    print(url, os.path.getsize(out) // 10**6, "MB", flush=True)

grab("https://www.sec.gov/files/company_tickers.json", "tickers.json")
grab("https://www.sec.gov/Archives/edgar/daily-index/xbrl/companyfacts.zip", "facts.zip")
tick = {}
for r in json.load(open("tickers.json")).values(): tick.setdefault(int(r["cik_str"]), []).append(r["ticker"])
want = set(open("sec/tickers.txt").read().split())
z = zipfile.ZipFile("facts.zip"); names = {int(n[3:13]): n for n in z.namelist() if n.startswith("CIK")}
out = {}
for cik, ts in tick.items():
    ts = [t for t in ts if t in want or t.replace("-", ".") in want or t.replace("-", "/") in want]
    if not ts or cik not in names: continue
    d = json.loads(z.read(names[cik])); g = (d.get("facts") or {}).get("us-gaap") or {}
    f = {}
    for tag in TAGS:
        best = {}
        for unit, vals in ((g.get(tag) or {}).get("units") or {}).items():
            if unit not in ("USD", "USD/shares", "shares"): continue
            for v in vals:
                k = (v.get("start"), v["end"])
                if v["end"] < "2006-06-01": continue
                if k not in best or v["filed"] < best[k][1]: best[k] = (v["val"], v["filed"])
        if best: f[tag] = sorted([[k[0], k[1], v[0], v[1]] for k, v in best.items()], key=lambda x: (x[1], x[0] or ""))
    if f:
        for t in ts: out[t] = {"cik": cik, "name": d.get("entityName"), "f": f}
os.makedirs("sec_out", exist_ok=True)
with gzip.open("sec_out/facts.json.gz", "wt", compresslevel=9) as h: json.dump(out, h, separators=(",", ":"))
print("sirket", len(out), os.path.getsize("sec_out/facts.json.gz") // 10**6, "MB")

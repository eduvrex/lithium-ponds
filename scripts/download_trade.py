"""Chile's monthly lithium carbonate exports (UN Comtrade, HS 2836.91) and daily stock prices (Yahoo).
Prints which months exist, never the values, so it can run before the plan is final."""
import json, os, time, urllib.request
import landsat  # sets the certificate bundle
import pandas as pd

def get(url):
    for wait in (2, 4, 8, 16, 30):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=40))
        except Exception as e:
            if "Quota" in str(e): raise SystemExit("The UN's free quota is used up. Run this again later; it picks up where it stopped.")
            err = e; time.sleep(wait)
    print("failed", url[-90:], err)

def exports():
    path = "data/exports_comtrade.csv"
    t = pd.read_csv(path, dtype={"month": str}) if os.path.exists(path) else pd.DataFrame(columns=["month", "kg", "usd"])
    every = [f"{y}-{m:02d}" for y in range(2005, 2027) for m in range(1, 13) if (y, m) <= (2026, 10)]
    for p in every:
        if p in set(t.month): continue
        d = get("https://comtradeapi.un.org/public/v1/preview/C/M/HS?reporterCode=152&cmdCode=283691&flowCode=X&partnerCode=0"
                f"&period={p.replace('-', '')}")
        rows = [r for r in (d or {}).get("data") or [] if r["partner2Code"] == 0 and r["customsCode"] == "C00" and r["motCode"] == 0]
        if len(rows) == 1:
            t.loc[len(t)] = [p, rows[0]["netWgt"], rows[0]["primaryValue"]]
            t.sort_values("month").to_csv(path, index=False)
        time.sleep(3)
    print("export months", len(t), "without weight", int((t.kg.astype(float) <= 0).sum()), "missing", [m for m in every if m not in set(t.month)], flush=True)

def stocks():
    out = {}
    for s in ("ALB", "SQM", "LIT", "SPY"):
        r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=1104537600&period2=1798070400&interval=1d&events=div")["chart"]["result"][0]
        q, a = r["indicators"]["quote"][0], r["indicators"]["adjclose"][0]["adjclose"]
        i = pd.to_datetime(r["timestamp"], unit="s").normalize()
        out[s + "_open"] = pd.Series(q["open"], i) * pd.Series(a, i) / pd.Series(q["close"], i)   # adjusted for dividends and splits
        out[s] = pd.Series(a, i)
    t = pd.DataFrame(out); t.index.name = "date"; t.to_csv("data/stocks.csv")
    print("stock days", len(t), t.index[0].date(), t.index[-1].date())

if __name__ == "__main__":
    if not os.path.exists("data/stocks.csv"): stocks()   # delete the file to refresh prices
    exports()

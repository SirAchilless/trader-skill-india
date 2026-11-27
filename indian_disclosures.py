"""Import researched Indian filings. No network, SEC endpoints, or fabricated data."""
import argparse
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
from nse_bse_ticker import require_stock, evidence, today

def read(path):
    with open(path, encoding="utf-8") as f: return json.load(f)

def write(path, doc):
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")

def rows(doc, key):
    result = doc[key]
    if not isinstance(result, list): raise ValueError(key + " must be a list")
    seen = set()
    for row in result:
        require_stock(row["ticker"]); evidence(row)
        if key != "items" and row["ticker"] in seen: raise ValueError("duplicate ticker")
        seen.add(row["ticker"])
    return result

def targets(doc, top=None):
    holdings = rows(doc, "holdings")
    if not holdings: raise ValueError("no Indian holdings")
    periods = {r["as_of"] for r in holdings}
    if len(periods) != 1: raise ValueError("holdings must share a reporting date")
    for r in holdings:
        value = float(r["value_inr"])
        if not math.isfinite(value) or value <= 0: raise ValueError("value_inr must be positive and finite")
    ordered = sorted(holdings, key=lambda r: -float(r["value_inr"]))
    selected = ordered[:top] if top else ordered
    total = sum(float(r["value_inr"]) for r in selected)
    weights = [dict(r, weight=round(float(r["value_inr"]) / total * 100, 6)) for r in selected]
    weights[-1]["weight"] = round(weights[-1]["weight"] + 100 - sum(r["weight"] for r in weights), 6)
    return {"source": doc.get("source", "Indian public disclosures"), "as_of": next(iter(periods)),
            "currency": "INR", "weights": weights,
            "note": "Weights of disclosed selected holdings only; not a complete investor portfolio or current trades."}

def differences(current, previous):
    now = {r["ticker"]: r for r in rows(current, "holdings")}
    old = {r["ticker"]: r for r in rows(previous, "holdings")}
    out = []
    for t in sorted(now.keys() | old.keys()):
        a, b = old.get(t), now.get(t)
        if a is None or b is None:
            change = "newly disclosed" if b else "no longer disclosed; sale not proven"
        elif "shares" not in a or "shares" not in b:
            change = "share-count comparison unavailable"
        else:
            change = "more" if b["shares"] > a["shares"] else "fewer" if b["shares"] < a["shares"] else "unchanged"
        out.append({"ticker": t, "change": change, "previous": a, "current": b})
    return out

def monitor(doc, tickers, state, now, hours, show_all):
    items = rows(doc, "items")
    shown = []
    for item in items:
        if tickers and item["ticker"] not in tickers: continue
        stamp = dt.datetime.fromisoformat(item["published_at"].replace("Z", "+00:00"))
        if stamp.tzinfo is None: raise ValueError("published_at needs a timezone")
        if not 0 <= (now - stamp).total_seconds() <= hours * 3600: continue
        ident = hashlib.sha256((item["ticker"] + item["source_url"] + item.get("id", item["published_at"])).encode()).hexdigest()
        if show_all or ident not in state: shown.append(dict(item, new=ident not in state))
        state[ident] = now.isoformat()
    cutoff = now - dt.timedelta(days=30)
    state = {k: v for k, v in state.items() if dt.datetime.fromisoformat(v) >= cutoff}
    shown.sort(key=lambda r: dt.datetime.fromisoformat(r["published_at"].replace("Z", "+00:00")), reverse=True)
    return shown, state

def main(mode):
    ap = argparse.ArgumentParser(description="Indian filings imported from authenticated source documents; no network")
    ap.add_argument("tickers", nargs="*")
    ap.add_argument("--input", required=True, help="researched JSON with source_url and as_of per row")
    ap.add_argument("--out"); ap.add_argument("--metrics")
    ap.add_argument("--previous"); ap.add_argument("--top", type=int)
    ap.add_argument("--state", default="trader/state/" + mode + ".json")
    ap.add_argument("--hours", type=float, default=24)
    ap.add_argument("--all", action="store_true"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        for t in a.tickers: require_stock(t)
        doc = read(a.input)
        if mode == "copycat":
            if a.top is not None and a.top <= 0: raise ValueError("top must be positive")
            result = targets(doc, a.top)
            if a.previous: result["changes"] = differences(doc, read(a.previous))
        elif mode == "analyst":
            companies = rows(doc, "companies")
            companies = [r for r in companies if not a.tickers or r["ticker"] in a.tickers]
            missing = set(a.tickers) - {r["ticker"] for r in companies}
            if missing: raise ValueError("missing requested companies: " + ", ".join(sorted(missing)))
            result = {"currency": "INR", "companies": companies,
                      "note": "Metrics extracted/calculated from the linked filings; inspect source documents."}
        else:
            tickers = a.tickers
            if not tickers:
                for path, key in [("trader/portfolio.json", "positions"), ("trader/targets.json", "weights")]:
                    if Path(path).exists():
                        tickers = [r["ticker"] for r in read(path).get(key, [])]
                        if tickers: break
            if not tickers: raise ValueError("provide tickers or a portfolio/targets watchlist")
            for t in tickers: require_stock(t)
            state = read(a.state) if Path(a.state).exists() else {}
            found, state = monitor(doc, tickers, state, dt.datetime.now(dt.timezone.utc), a.hours, a.all)
            result = {"items": found, "source": "Indian public filings and verified news"}
            if not a.dry_run: write(a.state, state)
        if a.out or a.metrics: write(a.out or a.metrics, result)
        print(json.dumps(result, indent=2))
        return 0 if mode in ("analyst", "copycat") or result["items"] else 1
    except (ValueError, KeyError, TypeError, OSError) as e:
        ap.exit(2, "Indian disclosures: %s\n" % e)

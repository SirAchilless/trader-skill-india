import ast
import datetime as dt
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import nse_bse_ticker as india
import indian_disclosures as disclosures

def load(folder, name):
    spec = importlib.util.spec_from_file_location(folder.replace("-", "_"), ROOT / folder / name)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

screen = load("trader-screener", "screen.py")
size = load("trader-budget", "size.py")
risk = load("trader-risk", "check.py")
broker = load("trader-broker", "ticket.py")
alerts = load("trader-alerts", "alerts.py")
tax = load("trader-tax", "lots.py")
rebalance = load("trader-rebalance", "rebalance.py")

class India(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.listing = Path(self.tmp.name) / "listings.json"
        self.rows = [dict(exchange="NSE", symbol=t, isin="INE002A01018", instrument_type="stock",
                          status="active", source_url="https://www.nseindia.in/listings")
                     for t in ("RELIANCE", "TCS", "M&M", "3MINDIA", "BAJAJ-AUTO")]
        self.rows += [dict(exchange="BSE", symbol="544123", isin="INE002A01018", instrument_type="stock",
                           status="active", source_url="https://www.bseindia.com/listings", yahoo_symbol="EXAMPLE.BO")]
        self.save()
        self.env = patch.dict(os.environ, {"INDIA_LISTINGS": str(self.listing)}); self.env.start(); self.addCleanup(self.env.stop)
        self.cfg = dict(size.DEFAULTS, budget=100000, max_position_pct=60, min_order_inr=500, max_order_inr=60000)
    def save(self, date=None):
        self.listing.write_text(json.dumps(dict(as_of=date or india.today().isoformat(), securities=self.rows)))
    def order(self, symbol="NSE:RELIANCE", qty="10"):
        return dict(symbol=symbol, qty=qty, side="buy", type="market", time_in_force="day")
    def test_real_identity_gate(self):
        for t in ("NSE:RELIANCE", "NSE:M&M", "NSE:3MINDIA", "NSE:BAJAJ-AUTO", "BSE:544123"):
            self.assertTrue(india.is_valid_ticker(t), t)
        for t in ("AAPL", "NSE:AAPL", "AAPL.NS", "NYSE:IBM", "^NSEI", "BTC/USD", "NSE:NIFTY50"):
            self.assertFalse(india.is_valid_ticker(t), t)
        self.assertEqual(india.resolve("RELIANCE.NS"), "NSE:RELIANCE")
    def test_stale_missing_and_nonstock(self):
        self.save((india.today() - dt.timedelta(days=8)).isoformat())
        self.assertFalse(india.is_valid_ticker("NSE:RELIANCE"))
        self.rows[0]["instrument_type"] = "etf"; self.save()
        self.assertFalse(india.is_valid_ticker("NSE:RELIANCE"))
        self.listing.unlink(); self.assertFalse(india.is_valid_ticker("NSE:TCS"))
    def test_unofficial_listing_rejected(self):
        self.rows[0]["source_url"] = "https://nseindia.in.example.org/listings"; self.save()
        self.assertFalse(india.is_valid_ticker("NSE:RELIANCE"))
    def test_screen_cannot_skip_universe(self):
        result = screen.screen([dict(ticker="AAPL", growth=99),dict(ticker="NSE:TCS", growth=20)],
                               dict(rules=[dict(metric="growth", op=">", value=10)], missing="skip"))
        self.assertEqual([r["ticker"] for r in result if r["passed"]], ["NSE:TCS"])
        self.assertIn("universe", next(r for r in result if r["ticker"]=="AAPL")["fails"][0])
    def test_budget_risk_fingerprint_flow(self):
        rows = size.parse_weights({"NSE:RELIANCE": 60, "NSE:TCS": 40})
        res = size.size(rows, self.cfg, prices={"NSE:RELIANCE": 1000, "NSE:TCS": 3000})
        orders = size.orders_from(res)
        self.assertAlmostEqual(res["invested"] + res["idle"] + res["cash_buffer"], 100000)
        self.assertTrue(all("qty" in o and "notional" not in o for o in orders))
        check = risk.check(orders, self.cfg, prices={"NSE:RELIANCE":1000,"NSE:TCS":3000})
        self.assertEqual(check["block"],0)
        self.assertEqual(broker.fingerprint(orders[0]),risk.fingerprint(orders[0]))
        self.assertNotEqual(broker.fingerprint(orders[0]),broker.fingerprint(dict(orders[0],qty="99")))
    def test_risk_foreign_fractional_limits(self):
        for o in [self.order("AAPL"),self.order(qty="1.5"),self.order(qty="nan"),self.order(qty="100")]:
            self.assertEqual(risk.check([o],self.cfg,prices={o["symbol"]:1000})["block"],1)
        with self.assertRaises(risk.RiskError): risk.check([self.order()],dict(self.cfg,allow_margin=True))
    def test_approval_one_ticket(self):
        o=self.order(); batch=["NSE:RELIANCE","NSE:TCS"]
        for reply in ("yes to all", "yes NSE:TCS", "yes TCS", "yes but wait", "yes 999"):
            self.assertFalse(broker.parse_yes(reply,o,batch)[0],reply)
        self.assertTrue(broker.parse_yes("yes NSE:RELIANCE 10",o,batch)[0])
        self.assertTrue(broker.parse_yes("yes BSE:544123",self.order("BSE:544123"),[])[0])
    def test_disclosures_and_no_sec(self):
        row=dict(ticker="NSE:TCS",value_inr=6000,as_of="2026-09-30",source_url="https://www.bseindia.com/filing.pdf")
        doc=dict(holdings=[row,dict(row,ticker="NSE:RELIANCE",value_inr=4000)])
        out=disclosures.targets(doc)
        self.assertEqual(sum(w["weight"] for w in out["weights"]),100)
        for url in ("https://www.sec.gov/filing", "https://data.sec.gov/facts"):
            with self.assertRaises(ValueError): disclosures.targets(dict(holdings=[dict(row,source_url=url)]))
        with self.assertRaises(ValueError): disclosures.targets(dict(holdings=[dict(row,ticker="AAPL")]))
    def test_news_once(self):
        now=dt.datetime.now(dt.timezone.utc)
        item=dict(ticker="NSE:TCS",as_of=india.today().isoformat(),published_at=now.isoformat(),
                  source_url="https://www.bseindia.com/announcement.pdf",title="Synthetic test")
        shown,state=disclosures.monitor(dict(items=[item]),["NSE:TCS"],{},now,24,False)
        self.assertEqual(len(shown),1)
        self.assertEqual(disclosures.monitor(dict(items=[item]),["NSE:TCS"],state,now,24,False)[0],[])
    def test_calendar_unknown_holiday_special_session(self):
        path=Path(self.tmp.name)/"calendar.json"
        with patch.dict(os.environ,{"INDIA_CALENDAR":str(path)}):
            self.assertFalse(alerts.market_status(alerts.parse_now("2026-11-27T10:00"))["open"])
            path.write_text(json.dumps(dict(exchange="NSE",source_url="https://www.nseindia.in/calendar",
                  sessions={"2026-11-27":[],"2026-11-28":[["18:00","19:00"]]})))
            self.assertFalse(alerts.market_status(alerts.parse_now("2026-11-27T10:00"))["open"])
            self.assertTrue(alerts.market_status(alerts.parse_now("2026-11-28T18:30"))["open"])
    def test_quotes_never_fetch_foreign(self):
        with patch.object(alerts,"fetch") as fetch:
            q,e=alerts.get_quotes(["AAPL"]); self.assertFalse(q);self.assertTrue(e);fetch.assert_not_called()
        self.assertIn("RELIANCE.NS",alerts.yahoo_url("NSE:RELIANCE"))
        payload=json.dumps(dict(chart=dict(result=[dict(meta=dict(currency="USD",regularMarketPrice=100))])))
        with self.assertRaises(alerts.AlertError): alerts.parse_yahoo(payload,"NSE:RELIANCE")
    def test_fifo_harvest_and_financial_year(self):
        pf=dict(cash=0,positions=[dict(ticker="NSE:TCS",lots=[
            dict(id="old",date="2024-01-01",shares=10,cost=100),
            dict(id="new",date="2026-01-01",shares=10,cost=1000)])])
        # The newest lot has a loss at 50, but selling 10 shares consumes profitable FIFO lots.
        self.assertEqual(tax.harvest(pf,{"NSE:TCS":50},india.today(),min_loss=1),[])
        st=dict(realized=[dict(date="2026-03-31",short=10),dict(date="2026-04-01",short=20)])
        self.assertEqual(tax.realized_ytd(st,2026)["short"],20)
        self.assertEqual(tax.wash_check(),[])
    def test_rebalance_preserves_buffer(self):
        pf=dict(cash=10000,positions=[dict(ticker="NSE:RELIANCE",shares=80)])
        out=rebalance.plan(pf,{"NSE:RELIANCE":1000,"NSE:TCS":3000},{"NSE:RELIANCE":50,"NSE:TCS":50},self.cfg)
        self.assertGreaterEqual(out["cash_after"],out["cash_buffer"])
        self.assertEqual(out["orders"][0]["side"],"sell")
    def test_every_cli_help_and_syntax(self):
        for p in ROOT.rglob("*.py"):
            ast.parse(p.read_text(encoding="utf-8"))
        for p in ROOT.glob("trader-*/*.py"):
            run=subprocess.run([sys.executable,"-B",str(p),"--help"],capture_output=True,text=True)
            self.assertEqual(run.returncode,0,str(p)+run.stderr)

if __name__ == "__main__": unittest.main()

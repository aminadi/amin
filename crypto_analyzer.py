#!/usr/bin/env python3
"""
تحلیلگر کریپتو + طلا
نصب:  pip install ccxt pandas numpy requests yfinance feedparser
اجرا: python crypto_analyzer.py                    (نرخ دلار خودکار از نوبیتکس)
      python crypto_analyzer.py --usd 98000        (نرخ دلار دستی، به تومان)
      python crypto_analyzer.py BTC ETH SOL        (لیست دلخواه)
داده‌ی قیمت: نوبیتکس (بدون VPN). طلا: gold.csv یا توکن طلای نوبیتکس. VPN فقط اختیاری است.

نکته برای ایران: صرافی‌ها و CoinGecko/Yahoo ممکنه بدون VPN باز نشن.
این ابزار کمک‌تصمیمه، نه توصیه مالی؛ پیش‌بینی قطعی وجود نداره.
"""
import sys
import time
import numpy as np
import pandas as pd
import requests

STABLES = {"USDT", "USDC", "DAI", "FDUSD", "TUSD", "USDE", "PYUSD", "USDS", "BUSD", "USD1"}
FALLBACK = ["BTC", "ETH", "BNB", "XRP", "SOL", "ADA", "DOGE", "TRX", "AVAX", "LINK",
            "DOT", "LTC", "BCH", "NEAR", "UNI", "ATOM", "XLM", "ETC", "FIL", "APT"]
EXCHANGES = ["kucoin", "okx", "gateio", "bybit", "mexc"]
BUY_THR, SELL_THR = 30, -30      # آستانه امتیاز نهایی
SIG_THR, HOLD_DAYS = 35, 10      # پارامترهای بک‌تست


# ---------------- اندیکاتورها ----------------
def ema(s, n):
    return s.ewm(span=n, adjust=False).mean()


def rsi(c, n=14):
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def atr(df, n=14):
    tr = pd.concat([df.high - df.low, (df.high - df.close.shift()).abs(),
                    (df.low - df.close.shift()).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def adx(df, n=14):
    up, dn = df.high.diff(), -df.low.diff()
    pdm = pd.Series(np.where((up > dn) & (up > 0), up, 0.0), index=df.index)
    ndm = pd.Series(np.where((dn > up) & (dn > 0), dn, 0.0), index=df.index)
    a = atr(df, n)
    pdi = 100 * pdm.ewm(alpha=1 / n, adjust=False).mean() / a
    ndi = 100 * ndm.ewm(alpha=1 / n, adjust=False).mean() / a
    dx = 100 * (pdi - ndi).abs() / (pdi + ndi).replace(0, np.nan)
    return dx.ewm(alpha=1 / n, adjust=False).mean()


def tech_score(df):
    """امتیاز تکنیکال -100..+100 برای هر کندل (ترکیب ۷ اندیکاتور)."""
    c = df.close
    e20, e50, e200 = ema(c, 20), ema(c, 50), ema(c, 200)
    trend = (np.sign(e20 - e50) + np.sign(e50 - e200)) / 2
    trend = trend * np.where(adx(df) < 20, 0.5, 1.0)           # روند ضعیف = وزن کمتر

    macd = ema(c, 12) - ema(c, 26)
    hist = macd - ema(macd, 9)
    m = (np.sign(hist) + np.sign(hist.diff())) / 2

    r = rsi(c)
    r_s = np.where(r < 30, 1, np.where(r > 70, -1, (r - 50) / 40))

    ma, sd = c.rolling(20).mean(), c.rolling(20).std()
    pb = (c - (ma - 2 * sd)) / (4 * sd).replace(0, np.nan)
    bb = np.where(pb < 0.1, 1, np.where(pb > 0.9, -1, 0))

    rr = rsi(c)
    k = (rr - rr.rolling(14).min()) / (rr.rolling(14).max() - rr.rolling(14).min()).replace(0, np.nan)
    st = np.where(k < 0.2, 1, np.where(k > 0.8, -1, 0))

    obv = (np.sign(c.diff()).fillna(0) * df.volume).cumsum()
    ob = np.sign(obv - obv.rolling(20).mean())

    total = 30 * trend + 20 * m + 15 * r_s + 10 * bb + 10 * st + 10 * ob
    return (total * 100 / 95).fillna(0)


def backtest(df):
    """آیا سیگنال خرید این ابزار روی همین دارایی در گذشته جواب داده؟"""
    s = tech_score(df)
    fwd = df.close.shift(-HOLD_DAYS) / df.close - 1
    sig = s >= SIG_THR
    entry = sig & ~sig.shift(1, fill_value=False)
    r = fwd[entry].dropna()
    base = fwd.dropna().mean()
    if len(r) < 8:
        return dict(n=len(r), win=np.nan, avg=np.nan, edge=np.nan, reliable=False)
    half = r.iloc[len(r) // 2:]                                  # نیمه دوم = تست خارج از نمونه
    win, avg = (r > 0).mean(), r.mean()
    reliable = win >= 0.55 and avg > base and (half > 0).mean() >= 0.5
    return dict(n=len(r), win=win, avg=avg, edge=avg - base, reliable=bool(reliable))


def analyze(df):
    if df is None or len(df) < 250:
        return None
    wk = df.resample("W").agg({"open": "first", "high": "max", "low": "min",
                               "close": "last", "volume": "sum"}).dropna()
    d_score = tech_score(df).iloc[-1]
    w_score = tech_score(wk).iloc[-1] if len(wk) > 60 else 0
    tech = 0.6 * d_score + 0.4 * w_score                         # تایید چندزمانی
    c = df.close
    e20, e50, e200 = ema(c, 20).iloc[-1], ema(c, 50).iloc[-1], ema(c, 200).iloc[-1]
    macd = ema(c, 12) - ema(c, 26)
    hist = (macd - ema(macd, 9)).iloc[-1]
    info = dict(rsi=float(rsi(c).iloc[-1]), adx=float(adx(df).iloc[-1]),
                trend="صعودی" if e20 > e50 > e200 else ("نزولی" if e20 < e50 < e200 else "خنثی/مختلط"),
                macd="مثبت" if hist > 0 else "منفی")
    return dict(tech=tech, d=d_score, w=w_score, price=c.iloc[-1],
                atr=atr(df).iloc[-1], bt=backtest(df), info=info)


# ---------------- فاندامنتال و خبر ----------------
def fetch_markets():
    try:
        r = requests.get("https://api.coingecko.com/api/v3/coins/markets",
                         params=dict(vs_currency="usd", order="market_cap_desc", per_page=120, page=1),
                         timeout=8)
        r.raise_for_status()
        return [x for x in r.json() if x["symbol"].upper() not in STABLES][:100]
    except Exception as e:
        print("[i] CoinGecko بدون VPN در دسترس نیست؛ لیست و حجم از خود نوبیتکس گرفته می‌شود.")
        return None


def fund_score(row):
    if not row:
        return 0.0
    if "nb_rank" in row:                      # حالت بدون CoinGecko: فقط نقدشوندگی در نوبیتکس
        r = row["nb_rank"]
        return 40.0 if r <= 10 else (10.0 if r <= 30 else -20.0)
    s = 0.0
    liq = (row.get("total_volume") or 0) / max(row.get("market_cap") or 1, 1)
    s += 35 if liq > 0.05 else (-35 if liq < 0.01 else 0)        # نقدشوندگی
    mx, ci = row.get("max_supply"), row.get("circulating_supply")
    if mx and ci:
        ratio = ci / mx
        s += 35 if ratio > 0.8 else (-35 if ratio < 0.4 else 0)  # ریسک تورم/آزادسازی توکن
    rank = row.get("market_cap_rank") or 100
    s += 30 if rank <= 20 else (-15 if rank > 60 else 0)         # اندازه و اعتبار
    return s


POS = ["approve", "etf", "partnership", "upgrade", "adoption", "surge", "rally", "launch", "record", "integration"]
NEG = ["hack", "exploit", "lawsuit", "sec sues", "ban", "crash", "delist", "fraud", "outage", "dump", "bankrupt"]


def load_news():
    try:
        import feedparser
    except ImportError:
        return []
    out = []
    for u in ["https://cointelegraph.com/rss", "https://www.coindesk.com/arc/outboundfeeds/rss/"]:
        try:
            out += [(e.get("title", "") + " " + e.get("summary", "")).lower() for e in feedparser.parse(u).entries[:60]]
        except Exception:
            pass
    return out


def news_score(news, name, sym):
    hits = [t for t in news if (name.lower() != sym.lower() and name.lower() in t) or f" {sym.lower()} " in f" {t} "]
    p = sum(any(w in t for w in POS) for t in hits)
    n = sum(any(w in t for w in NEG) for t in hits)
    return 100 * (p - n) / (p + n + 1), len(hits)


# ---------------- داده بازار ----------------
def get_exchange():
    try:
        import ccxt
    except ImportError:
        return None
    for name in EXCHANGES:
        try:
            ex = getattr(ccxt, name)({"enableRateLimit": True})
            ex.load_markets()
            print(f"[+] صرافی: {name}")
            return ex
        except Exception:
            continue
    return None


def fetch_ohlcv(ex, sym):
    try:
        raw = ex.fetch_ohlcv(f"{sym}/USDT", "1d", limit=1000)
        df = pd.DataFrame(raw, columns=["t", "open", "high", "low", "close", "volume"])
        df.index = pd.to_datetime(df.pop("t"), unit="ms")
        return df
    except Exception:
        return None


def fetch_gold():
    """طلا: ۱) gold.csv دستی  ۲) توکن طلای نوبیتکس (PAXG/XAUT)  ۳) یاهو (نیاز به VPN)."""
    import os
    if os.path.exists("gold.csv"):
        try:
            df = pd.read_csv("gold.csv")
            df.columns = [c.lower().strip() for c in df.columns]
            df.index = pd.to_datetime(df.pop("date"))
            for c in ["open", "high", "low"]:
                if c not in df:
                    df[c] = df["close"]
            if "volume" not in df:
                df["volume"] = 1.0
            print("[+] طلا: از gold.csv خوانده شد")
            return df[["open", "high", "low", "close", "volume"]].sort_index().astype(float)
        except Exception as e:
            print(f"[!] gold.csv خوانده نشد: {e}")
    for sym in ["PAXG", "XAUT"]:
        df = nobitex_ohlcv(sym)
        if df is not None and len(df) >= 250:
            print(f"[+] طلا: از توکن {sym} در نوبیتکس (قیمت هر اونس دلاری)")
            return df
    try:
        import yfinance as yf
        df = yf.download("GC=F", period="5y", interval="1d", auto_adjust=True, progress=False, timeout=10)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df.columns = [c.lower() for c in df.columns]
        print("[+] طلا: از Yahoo Finance")
        return df[["open", "high", "low", "close", "volume"]].dropna()
    except Exception:
        print("[!] داده‌ی طلا بدون VPN پیدا نشد؛ فایل gold.csv (ستون‌های date,close) کنار برنامه بگذار.")
        return None


NOBITEX = "https://api.nobitex.ir"
NOBITEX_IRT_IS_RIAL = True   # اگه نرخ چاپ‌شده ۱۰ برابر واقعیت بود این رو False کن


def nobitex_ohlcv(sym):
    try:
        now = int(time.time())
        r = requests.get(f"{NOBITEX}/market/udf/history", timeout=20,
                         params={"symbol": f"{sym}USDT", "resolution": "D",
                                 "from": now - 1000 * 86400, "to": now})
        j = r.json()
        if j.get("s") != "ok" or not j.get("t"):
            return None
        df = pd.DataFrame({"open": j["o"], "high": j["h"], "low": j["l"],
                           "close": j["c"], "volume": j["v"]},
                          index=pd.to_datetime(j["t"], unit="s")).astype(float)
        return df
    except Exception:
        return None


def usd_rate_toman(manual=None):
    """نرخ دلار به تومان: دستی (اولویت) یا آخرین معامله‌ی USDT/IRT در نوبیتکس."""
    if manual:
        return float(manual), "دستی"
    try:
        j = requests.get(f"{NOBITEX}/v2/orderbook/USDTIRT", timeout=15).json()
        p = float(j["lastTradePrice"])
        return (p / 10 if NOBITEX_IRT_IS_RIAL else p), "نوبیتکس (USDT/IRT)"
    except Exception as e:
        print(f"[!] نرخ دلار گرفته نشد ({e}); با --usd وارد کن.")
        return None, ""


CANDIDATES = ["BTC", "ETH", "USDT", "BNB", "XRP", "SOL", "ADA", "DOGE", "TRX", "AVAX", "LINK", "DOT", "LTC",
              "BCH", "NEAR", "UNI", "ATOM", "XLM", "ETC", "FIL", "APT", "SHIB", "TON", "AAVE", "ALGO", "ARB",
              "OP", "INJ", "SUI", "HBAR", "ICP", "MKR", "GRT", "SAND", "MANA", "AXS", "FTM", "EGLD", "THETA",
              "FLOW", "CHZ", "CRV", "SNX", "COMP", "1INCH", "LDO", "RUNE", "KAVA", "ZEC", "DASH", "EOS", "XTZ",
              "NEO", "IOTA", "ENJ", "BAT", "ZIL", "GALA", "APE", "DYDX", "IMX", "PEPE", "FLOKI", "WLD", "SEI",
              "TIA", "JUP", "ENS", "MASK", "ANKR", "LRC", "STORJ", "SXP", "CELR", "ONE", "QTUM", "WOO", "BLUR",
              "GMT", "TRB", "CVX", "RDNT", "STX", "PYTH", "ORDI", "NOT", "TAO", "FET", "RNDR", "AGIX", "OCEAN"]


def nobitex_coin_list(n=100):
    """لیست ارزها و رتبه‌ی حجم معامله از خود نوبیتکس (بدون VPN)."""
    syms = [c for c in CANDIDATES if c not in STABLES]
    vols = {}
    try:
        j = requests.get(f"{NOBITEX}/market/stats", timeout=20,
                         params={"srcCurrency": ",".join(x.lower() for x in syms),
                                 "dstCurrency": "usdt"}).json()
        for k, v in j.get("stats", {}).items():
            src = k.split("-")[0].upper()
            vols[src] = float(v.get("volumeDst") or 0) or float(v.get("volumeSrc") or 0) * float(v.get("latest") or 0)
    except Exception:
        pass
    order = sorted(vols, key=vols.get, reverse=True) if vols else syms
    order = order[:n]
    coins = [{"symbol": x.lower(), "name": x} for x in order]
    return coins, {x: {"nb_rank": i + 1} for i, x in enumerate(order)}


def get_ohlcv(ex, sym):
    df = nobitex_ohlcv(sym)
    if df is not None and len(df) >= 250:
        return df
    return fetch_ohlcv(ex, sym) if ex else None


def tv_reco(sym, gold=False):
    """نظر تجمیعی TradingView (حدود ۲۶ اندیکاتور و میانگین متحرک) روی تایم‌فریم روزانه: -1 تا +1."""
    try:
        from tradingview_ta import TA_Handler, Interval
        h = TA_Handler(symbol="XAUUSD" if gold else f"{sym}USDT",
                       screener="forex" if gold else "crypto",
                       exchange="OANDA" if gold else "BINANCE",
                       interval=Interval.INTERVAL_1_DAY)
        rec = h.get_analysis().summary["RECOMMENDATION"]
        return {"STRONG_BUY": 1, "BUY": 0.5, "NEUTRAL": 0, "SELL": -0.5, "STRONG_SELL": -1}.get(rec)
    except Exception:
        return None


def fear_greed():
    """شاخص ترس و طمع بازار کریپتو (alternative.me): عدد ۰ تا ۱۰۰."""
    try:
        d = requests.get("https://api.alternative.me/fng/?limit=1", timeout=8).json()["data"][0]
        return int(d["value"]), d["value_classification"]
    except Exception:
        return None, ""


def position(capital_usd, risk_pct, entry, stop, max_share=0.20):
    """حجم معامله طوری که اگه حد ضرر خورد، فقط risk_pct درصد سرمایه از دست بره."""
    per = abs(entry - stop)
    if not per or not capital_usd:
        return 0.0, 0.0, 0.0
    value = min(capital_usd * risk_pct / 100 / per * entry, capital_usd * max_share)
    qty = value / entry
    return qty, value, qty * per


# ---------------- تصمیم نهایی ----------------
def decide(a, fund, news, tv=None, fg=None):
    total = 0.65 * a["tech"] + 0.20 * fund + 0.15 * news
    bt = a["bt"]
    agree = np.sign(a["d"]) == np.sign(a["w"])
    action = "BUY" if total >= BUY_THR else ("SELL" if total <= SELL_THR else "HOLD")
    note = ""
    if action == "BUY" and not bt["reliable"]:
        action, note = "HOLD", "سیگنال خرید ولی بک‌تست قابل اعتماد نیست"
    if action == "BUY" and not agree:
        action, note = "HOLD", "تایم‌فریم روزانه و هفتگی هم‌جهت نیستند"
    if action == "BUY" and tv is not None and tv < 0.5:
        action, note = "HOLD", "TradingView سیگنال خرید را تایید نکرد"
    if action == "BUY" and fg is not None and fg > 80:
        action, note = "HOLD", "بازار در طمع شدید است؛ ریسک اوج‌گیری بالاست"
    conf = 0
    if bt["reliable"]:
        conf += 40 + min(20, (bt["win"] - 0.55) * 200)
    conf += 20 if agree else 0
    conf += 20 if (tv is not None and tv >= 0.5) else 0
    if tv is None:
        conf = min(100, conf * 100 / 80)
    p, r = a["price"], a["atr"]
    lv = dict(entry=p, stop=p - 2 * r, target=p + 3 * r) if action == "BUY" else \
        dict(entry=p, stop=p + 2 * r, target=p - 3 * r) if action == "SELL" else dict(entry=p, stop=np.nan, target=np.nan)
    return dict(total=total, action=action, conf=round(conf), note=note, **lv)


def main():
    args = sys.argv[1:]
    manual = None
    if "--usd" in args:
        i = args.index("--usd")
        manual = float(args[i + 1])
        del args[i:i + 2]
    usd, src = usd_rate_toman(manual)
    if usd:
        print(f"[+] نرخ دلار: {usd:,.0f} تومان  (منبع: {src}) — درستی‌اش را چک کن")

    ex = get_exchange()          # اختیاری؛ برای ارزهایی که نوبیتکس ندارد
    if not ex:
        print("[i] صرافی بین‌المللی در دسترس نیست؛ فقط ارزهای نوبیتکس تحلیل می‌شوند.")
    mk = fetch_markets()
    mk_by = {x["symbol"].upper(): x for x in (mk or [])}
    if args:
        coins = [{"symbol": s.lower(), "name": s} for s in args]
    elif mk:
        coins = mk
    else:
        coins, mk_by = nobitex_coin_list()
    news = load_news()
    rows = []
    for c in coins:
        sym = c["symbol"].upper()
        a = analyze(get_ohlcv(ex, sym))
        if not a:
            continue
        ns, nh = news_score(news, c["name"], sym)
        d = decide(a, fund_score(mk_by.get(sym)), ns)
        rows.append(dict(asset=sym, price=a["price"], score=round(d["total"]), action=d["action"],
                         conf=d["conf"], win=a["bt"]["win"], n=a["bt"]["n"], entry=d["entry"],
                         stop=d["stop"], target=d["target"], news=nh, note=d["note"]))
        time.sleep(ex.rateLimit / 1000 if ex else 0.4)

    gold = analyze(fetch_gold())
    if gold:
        d = decide(gold, 0, 0)
        rows.append(dict(asset="GOLD(XAU/USD)", price=gold["price"], score=round(d["total"]), action=d["action"],
                         conf=d["conf"], win=gold["bt"]["win"], n=gold["bt"]["n"], entry=d["entry"],
                         stop=d["stop"], target=d["target"], news=0, note=d["note"]))

    out = pd.DataFrame(rows).sort_values("score", ascending=False)
    if usd:
        for col in ["price", "entry", "stop", "target"]:
            out[col + "_toman"] = (out[col] * usd).round(0)
    out.to_csv("analysis.csv", index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 250)
    print(out.round(4).to_string(index=False))
    print("\nذخیره شد: analysis.csv")
    print("win = نرخ برد تاریخی سیگنال خرید روی همین ارز، n = تعداد سیگنال‌ها؛ conf = اعتماد ۰ تا ۱۰۰")
    if gold and usd:
        g18 = gold["price"] / 31.1035 * 0.75 * usd
        print(f"طلای ۱۸ عیار (جهانی، نظری): حدود {g18:,.0f} تومان به ازای هر گرم")
        print("قیمت واقعی بازار ایران با این عدد فرق دارد (حباب، دلار بازار، مالیات و اجرت)؛ فقط برای مقایسه است.")


if __name__ == "__main__":
    main()

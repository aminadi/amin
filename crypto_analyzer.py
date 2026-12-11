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
import calendar
import datetime as _dt
import math
import os
import re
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


def uptrend_series(df, lag=7, tol=0.05):
    """فیلتر «نخر وقتی در حال ریزش است»: روند صعودی + قیمت بالای میانگین ۵۰ + افت ۷ روزه‌ی کمتر از ۵٪."""
    c = df.close
    e20, e50, e200 = ema(c, 20), ema(c, 50), ema(c, 200)
    return ((e20 > e50) & (e50 > e200) & (c > e50) & (c / c.shift(lag) > 1 - tol)).fillna(False)


def downtrend_series(df, lag=7, tol=0.05):
    c = df.close
    e20, e50, e200 = ema(c, 20), ema(c, 50), ema(c, 200)
    return ((e20 < e50) & (e50 < e200) & (c < e50) & (c / c.shift(lag) < 1 + tol)).fillna(False)


def backtest(df, short=False, hold=HOLD_DAYS, lag=7, tol=0.05, fee=0.0):
    """آیا سیگنال خرید این ابزار روی همین دارایی در گذشته جواب داده؟"""
    s = tech_score(df)
    fwd = df.close.shift(-hold) / df.close - 1
    if short:
        fwd = -fwd
        sig = (s <= -SIG_THR) & downtrend_series(df, lag, tol)
    else:
        sig = (s >= SIG_THR) & uptrend_series(df, lag, tol)
    fwd = fwd - fee                                              # سود خالص بعد از کارمزد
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
    live = None
    if df is not None and len(df) >= 2:
        live = float(df.close.iloc[-1])                      # قیمت لحظه‌ای برای نمایش و سطوح
        last = df.index[-1]
        if getattr(last, "tzinfo", None) is not None:
            last = last.tz_convert("UTC").tz_localize(None)
        if last + pd.Timedelta(days=1) > pd.Timestamp.now("UTC").tz_localize(None):
            df = df.iloc[:-1]                                # کندل روزانه‌ی نیمه‌کاره حذف می‌شود تا سیگنال ثابت بماند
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
                macd="مثبت" if hist > 0 else "منفی",
                uptrend=bool(uptrend_series(df).iloc[-1]),
                downtrend=bool(downtrend_series(df).iloc[-1]),
                chg7=float(c.iloc[-1] / c.iloc[-8] - 1) if len(c) > 8 else 0.0)
    return dict(tech=tech, d=d_score, w=w_score, price=live,
                atr=atr(df).iloc[-1], bt=backtest(df), bts=backtest(df, short=True), info=info,
                lv=dict(ema20=float(ema(c, 20).iloc[-1]), ema50=float(e50), ema200=float(e200),
                        hi55=float(c.iloc[-55:].max()), hi20=float(df.high.iloc[-20:].max()),
                        lo20=float(c.iloc[-20:].min()), lo10=float(df.low.iloc[-10:].min()),
                        ret90=float(c.iloc[-1] / c.iloc[-91] - 1) if len(c) > 91 else None))


# ---------------- فاندامنتال و خبر ----------------
def fetch_markets():
    try:
        r = requests.get("https://api.coingecko.com/api/v3/coins/markets",
                         params=dict(vs_currency="usd", order="market_cap_desc", per_page=120, page=1,
                                     price_change_percentage="7d,30d,200d"),
                         timeout=8)
        r.raise_for_status()
        return [x for x in r.json() if x["symbol"].upper() not in STABLES][:100]
    except Exception as e:
        print("[i] CoinGecko بدون VPN در دسترس نیست؛ لیست و حجم از خود نوبیتکس گرفته می‌شود.")
        return None


def llama_protocols():
    """TVL پروتکل‌ها از DefiLlama (رایگان، بدون کلید): {SYMBOL: {tvl, ch7, mcap}}."""
    try:
        j = requests.get("https://api.llama.fi/protocols", timeout=15).json()
    except Exception:
        return {}
    if not isinstance(j, list):
        return {}
    out = {}
    for p in j:
        sym = (p.get("symbol") or "").upper()
        tvl = p.get("tvl")
        if sym and sym != "-" and tvl and (sym not in out or tvl > out[sym]["tvl"]):
            out[sym] = dict(tvl=float(tvl), ch7=p.get("change_7d"), mcap=p.get("mcap"), name=p.get("name"))
    return out


def match_llama(llama, row, sym):
    """تطبیق با نماد؛ برای جلوگیری از اشتباه، ارزش بازارها باید هم‌مقیاس باشند."""
    e = (llama or {}).get(sym)
    if not e:
        return None
    mc = (row or {}).get("market_cap")
    if mc and e.get("mcap") and not (0.3 <= mc / e["mcap"] <= 3):
        return None
    return e


def dev_data(coin_id):
    """فعالیت توسعه‌دهنده + اطلاعات پروژه از CoinGecko (فقط برای کاندیدها؛ محدودیت نرخ دارد)."""
    try:
        j = requests.get(f"https://api.coingecko.com/api/v3/coins/{coin_id}", timeout=15,
                         params=dict(localization="false", tickers="false", market_data="false",
                                     community_data="true", developer_data="true", sparkline="false")).json()
        d, c, links = j.get("developer_data") or {}, j.get("community_data") or {}, j.get("links") or {}
        desc = re.sub("<[^>]+>", "", (j.get("description") or {}).get("en") or "")[:350]
        gh = [x for x in ((links.get("repos_url") or {}).get("github") or []) if x]
        return dict(commits=d.get("commit_count_4_weeks"), stars=d.get("stars"), desc=desc,
                    cats=[x for x in (j.get("categories") or []) if x][:4],
                    home=((links.get("homepage") or [""]) or [""])[0], github=gh[0] if gh else "",
                    genesis=j.get("genesis_date"), twitter=c.get("twitter_followers"))
    except Exception:
        return None


def fund_analysis(row, llama=None, dev=None):
    """فاندامنتال چندبخشی. خروجی: (امتیاز -100..+100، توضیح‌های فارسی، تعداد معیارهای سنجیده‌شده)."""
    if not row:
        return 0.0, ["داده‌ی فاندامنتال در دسترس نیست"], 0
    if "nb_rank" in row:                      # حالت بدون CoinGecko
        r = row["nb_rank"]
        return (40.0 if r <= 10 else (10.0 if r <= 30 else -20.0)), \
               [f"رتبه‌ی حجم معامله در نوبیتکس: {r} (بدون CoinGecko فقط همین سنجیده شد)"], 1
    parts, notes = [], []
    mc = row.get("market_cap") or 0
    vol = row.get("total_volume") or 0
    if mc:
        liq = vol / mc
        s = 1 if liq >= 0.05 else (0.3 if liq >= 0.02 else (0 if liq >= 0.01 else -1))
        parts.append((20, s))
        notes.append(f"نقدشوندگی {'خوب' if s > 0 else ('متوسط' if s == 0 else 'کم')}: حجم روزانه {liq * 100:.1f}٪ ارزش بازار")
    fdv, mx, ci = row.get("fully_diluted_valuation"), row.get("max_supply"), row.get("circulating_supply")
    ratio = (mc / fdv) if (mc and fdv) else ((ci / mx) if (ci and mx) else None)
    if ratio:
        s = 1 if ratio >= 0.8 else (0 if ratio >= 0.5 else (-0.5 if ratio >= 0.3 else -1))
        parts.append((20, s))
        notes.append(f"{ratio * 100:.0f}٪ از کل عرضه در گردش است؛ خطر رقیق‌شدن " + ("کم" if s > 0 else ("متوسط" if s == 0 else "زیاد")))
    if mc:
        rank = row.get("market_cap_rank") or 999
        s = 1 if rank <= 20 else (0.5 if rank <= 50 else (0 if rank <= 100 else (-0.5 if rank <= 200 else -1)))
        if mc < 5e7:
            s = -1
        parts.append((15, s))
        notes.append(f"رتبه‌ی {rank}، ارزش بازار حدود {mc / 1e6:,.0f} میلیون دلار" + (" (کوچک و پرریسک)" if mc < 5e7 else ""))
    ch200 = row.get("price_change_percentage_200d_in_currency")
    ch30 = row.get("price_change_percentage_30d_in_currency")
    ath = row.get("ath_change_percentage")
    if ch200 is not None or ath is not None:
        s, bits = 0.0, []
        if ch200 is not None:
            s += 0.5 if ch200 > 0 else -0.5
            bits.append(f"تغییر ۲۰۰ روزه {ch200:+.0f}٪")
        if ath is not None:
            s -= 0.5 if ath < -85 else 0
            bits.append(f"فاصله از اوج تاریخی {ath:.0f}٪")
        if ch30 is not None and ch30 > 150:
            s -= 0.5
            bits.append("رشد ۳۰ روزه بیش‌ازحد (داغ)")
        parts.append((10, max(-1, min(1, s))))
        notes.append("، ".join(bits))
    if llama and llama.get("tvl") and mc:
        ratio = mc / llama["tvl"]
        s = 1 if ratio < 1 else (0.3 if ratio < 3 else (-0.3 if ratio <= 10 else -0.8))
        if llama.get("ch7") is not None and llama["ch7"] < -15:
            s -= 0.5
        parts.append((20, max(-1, min(1, s))))
        notes.append(f"TVL حدود {llama['tvl'] / 1e6:,.0f} میلیون دلار؛ ارزش بازار به TVL = {ratio:.2f}")
    if dev and dev.get("commits") is not None and (dev.get("stars") or dev.get("commits")):
        c4 = dev["commits"] or 0
        s = 1 if c4 >= 30 else (0.5 if c4 >= 10 else (0 if c4 >= 1 else -0.5))
        parts.append((15, s))
        notes.append(f"{c4} کامیت در ۴ هفته‌ی اخیر (فعالیت توسعه‌دهنده)")
    if not parts:
        return 0.0, notes or ["داده‌ی کافی نیست"], 0
    score = 100 * sum(w * s for w, s in parts) / sum(w for w, _ in parts)
    return round(score, 1), notes, len(parts)


def fund_score(row, llama=None, dev=None):
    return fund_analysis(row, llama, dev)[0]


POS = ["approve", "etf", "partnership", "upgrade", "adoption", "surge", "rally", "launch", "record", "integration",
       "inflow", "buyback", "burn", "listing", "mainnet", "institutional", "all-time high"]
NEG = ["hack", "exploit", "lawsuit", "sec sues", "sec charges", "ban", "crash", "delist", "fraud", "outage", "dump",
       "bankrupt", "liquidat", "crackdown", "sanction", "outflow", "stolen", "investigation", "depeg", "rug"]
MACRO_POS = ["rate cut", "cuts rates", "cut rates", "dovish", "inflation cools", "inflation falls", "soft landing",
             "stimulus", "liquidity injection", "easing"]
MACRO_NEG = ["rate hike", "raises rates", "raise rates", "hawkish", "inflation rises", "hotter than expected",
             "tariff", "recession", "shutdown", "yields surge", "tightening", "sanctions"]
ALIASES = {"BTC": "bitcoin", "ETH": "ethereum", "XRP": "ripple", "SOL": "solana", "DOGE": "dogecoin", "ADA": "cardano",
           "SHIB": "shiba", "CHZ": "chiliz", "ZEC": "zcash", "XAUT": "tether gold", "LDO": "lido", "DYDX": "dydx",
           "RNDR": "render", "API3": "api3", "TRX": "tron", "AVAX": "avalanche", "LINK": "chainlink", "DOT": "polkadot",
           "LTC": "litecoin", "BNB": "binance coin", "JST": "justlend"}
FEEDS = ["https://cointelegraph.com/rss", "https://www.coindesk.com/arc/outboundfeeds/rss/", "https://decrypt.co/feed",
         "https://cryptoslate.com/feed/", "https://bitcoinmagazine.com/.rss/full/",
         "https://www.federalreserve.gov/feeds/press_all.xml"]


def load_news(max_age_h=168):
    """خبرها از چند منبع (کریپتو + اطلاعیه‌های رسمی فدرال رزرو) با سن هر خبر."""
    try:
        import feedparser
    except ImportError:
        return []
    now, out = time.time(), []
    for u in FEEDS:
        try:
            src = u.split("/")[2]
            for e in feedparser.parse(u).entries[:60]:
                pp = e.get("published_parsed") or e.get("updated_parsed")
                age = (now - calendar.timegm(pp)) / 3600 if pp else 24.0
                if age > max_age_h:
                    continue
                title = e.get("title", "")
                out.append(dict(title=title, text=(title + " " + e.get("summary", "")).lower(), age_h=age, src=src))
        except Exception:
            pass
    return out


def _txt(t):
    return t["text"] if isinstance(t, dict) else t


def _w(t):
    a = t.get("age_h", 24) if isinstance(t, dict) else 24
    return 1.0 if a < 24 else (0.6 if a < 72 else 0.3)


def _match(t, name, sym):
    txt = _txt(t)
    al = ALIASES.get(sym.upper())
    return (name.lower() != sym.lower() and name.lower() in txt) or f" {sym.lower()} " in f" {txt} " or bool(al and al in txt)


def news_score(news, name, sym):
    hits = [t for t in news if _match(t, name, sym)]
    p = n = 0.0
    for t in hits:
        txt, w = _txt(t), _w(t)
        p += w if any(x in txt for x in POS) else 0
        n += w if any(x in txt for x in NEG) else 0
    return 100 * (p - n) / (p + n + 1), len(hits)


def news_hits(news, name, sym, k=3):
    hits = [t for t in news if isinstance(t, dict) and _match(t, name, sym)]
    hits.sort(key=lambda t: t["age_h"])
    return [(t["title"], t["age_h"]) for t in hits[:k]]


def macro_mood(news):
    """فضای کلان (فدرال رزرو، تورم، نرخ بهره، تعرفه) از تیترهای ۷۲ ساعت اخیر؛ -100..+100 و تیترهای مرتبط."""
    s, titles = 0.0, []
    for t in news:
        if not isinstance(t, dict) or t["age_h"] > 72:
            continue
        pos = any(x in t["text"] for x in MACRO_POS)
        neg = any(x in t["text"] for x in MACRO_NEG)
        if pos or neg:
            s += _w(t) * (1 if pos else 0) - _w(t) * (1 if neg else 0)
            titles.append(t["title"])
        elif "federalreserve" in t["src"] and len(titles) < 3:
            titles.append("فدرال رزرو: " + t["title"])
    score = max(-100.0, min(100.0, 100 * s / (abs(s) + 2))) if s else 0.0
    label = "مثبت" if score > 25 else ("منفی" if score < -25 else "خنثی")
    return dict(score=score, label=label, titles=titles[:3])


# ---------------- رویدادهای مهم اقتصادی (فدرال رزرو و گزارش اشتغال) ----------------
def _utc(y, m, d, h, mi=0):
    return _dt.datetime(y, m, d, h, mi)


EVENTS = [   # تاریخ تصمیم FOMC (UTC) طبق تقویم رسمی فدرال رزرو؛ ۲۰۲۷ موقت است
    ("FOMC — تصمیم نرخ بهره‌ی فدرال رزرو", _utc(2026, 12, 9, 19)),
    ("FOMC — تصمیم نرخ بهره‌ی فدرال رزرو (موقت)", _utc(2027, 1, 27, 19)),
    ("FOMC — تصمیم نرخ بهره‌ی فدرال رزرو (موقت)", _utc(2027, 3, 17, 18)),
    ("FOMC — تصمیم نرخ بهره‌ی فدرال رزرو (موقت)", _utc(2027, 4, 28, 18)),
    ("FOMC — تصمیم نرخ بهره‌ی فدرال رزرو (موقت)", _utc(2027, 6, 9, 18)),
    ("FOMC — تصمیم نرخ بهره‌ی فدرال رزرو (موقت)", _utc(2027, 7, 28, 18)),
    ("FOMC — تصمیم نرخ بهره‌ی فدرال رزرو (موقت)", _utc(2027, 9, 15, 18)),
]


def _nfp(year, month):
    d = _dt.date(year, month, 1)
    d += _dt.timedelta(days=(4 - d.weekday()) % 7)
    return _utc(d.year, d.month, d.day, 12 if 4 <= month <= 10 else 13, 30)


def all_events(now=None):
    now = now or _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
    ev = list(EVENTS)
    extra = os.getenv("EXTRA_EVENTS", "")           # مثال: 2026-12-10T13:30|CPI;2027-01-13T13:30|CPI
    for part in extra.split(";"):
        try:
            when, name = part.split("|")
            ev.append((name.strip(), _dt.datetime.fromisoformat(when.strip())))
        except Exception:
            pass
    for k in range(-1, 3):
        idx = now.month - 1 + k
        ev.append(("NFP — گزارش اشتغال آمریکا (تقریبی)", _nfp(now.year + idx // 12, idx % 12 + 1)))
    return sorted(ev, key=lambda x: x[1])


def events_ahead(now=None, hours=72):
    now = now or _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
    return [(n, w, (w - now).total_seconds() / 3600) for n, w in all_events(now) if -2 <= (w - now).total_seconds() / 3600 <= hours]


def event_block(now=None, before_h=3.0, after_h=1.5):
    """اگر رویداد مهم نزدیک است متن هشدار می‌دهد (برای جلوگیری از ورود جدید)، وگرنه None."""
    for n, w, h in events_ahead(now, before_h):
        if -after_h <= h <= before_h:
            return f"رویداد مهم نزدیک است: {n}"
    return None


def funding_rate(sym):
    """نرخ فاندینگ قرارداد دائمی OKX (۸ ساعته). مثبت و بالا = ازدحام لانگ‌ها."""
    try:
        j = requests.get("https://www.okx.com/api/v5/public/funding-rate", params={"instId": f"{sym}-USDT-SWAP"}, timeout=8).json()
        return float(j["data"][0]["fundingRate"])
    except Exception:
        return None


def cq_onchain(api_key):
    """CryptoQuant (نیاز به کلید API): نتفلو صرافی‌ها برای BTC و ETH. z مثبت = ورود به صرافی‌ها = فشار فروش."""
    out = {}
    if not api_key:
        return out
    for asset in ("btc", "eth"):
        try:
            r = requests.get(f"https://api.cryptoquant.com/v1/{asset}/exchange-flows/netflow", timeout=15,
                             headers={"Authorization": f"Bearer {api_key}"},
                             params={"exchange": "all_exchange", "window": "day", "limit": 30})
            data = sorted(r.json()["result"]["data"], key=lambda x: x.get("date", ""))
            vals = [float(x["netflow_total"]) for x in data if x.get("netflow_total") is not None]
            if len(vals) >= 15:
                sd = float(np.std(vals))
                out[asset.upper()] = (sum(vals[-7:]) / 7) / sd if sd else 0.0
        except Exception:
            pass
    return out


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


def fetch_ohlcv(ex, sym, tf="1d"):
    try:
        raw = ex.fetch_ohlcv(f"{sym}/USDT", tf, limit=1000)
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


def nobitex_ohlcv(sym, res="D", secs=86400):
    try:
        now = int(time.time())
        r = requests.get(f"{NOBITEX}/market/udf/history", timeout=20,
                         params={"symbol": f"{sym}USDT", "resolution": res,
                                 "from": now - 1000 * secs, "to": now})
        j = r.json()
        if j.get("s") != "ok" or not j.get("t"):
            return None
        df = pd.DataFrame({"open": j["o"], "high": j["h"], "low": j["l"],
                           "close": j["c"], "volume": j["v"]},
                          index=pd.to_datetime(j["t"], unit="s")).astype(float)
        return df
    except Exception:
        return None


def _toman(p):
    p = float(p)
    return p / 10 if p > 1_500_000 else p      # اگر به ریال بود، به تومان


def usd_rate_toman(manual=None):
    """نرخ تتر/دلار به تومان: دستی (اولویت) یا از چند منبع ایرانی به‌ترتیب. اولین جواب معقول برگردانده می‌شود."""
    if manual:
        return float(manual), "دستی"
    tries = [
        ("نوبیتکس", lambda: _toman(requests.get(f"{NOBITEX}/v2/orderbook/USDTIRT", timeout=8).json()["lastTradePrice"])),
        ("نوبیتکس (آمار)", lambda: _toman(requests.get(f"{NOBITEX}/market/stats", timeout=8,
                                                       params={"srcCurrency": "usdt", "dstCurrency": "rls"}).json()["stats"]["usdt-rls"]["latest"])),
        ("والکس", lambda: _toman(requests.get("https://api.wallex.ir/v1/markets", timeout=8).json()["result"]["symbols"]["USDTTMN"]["stats"]["lastPrice"])),
    ]
    for name, fn in tries:
        try:
            v = fn()
            if 20_000 < v < 2_000_000:
                return v, name
        except Exception:
            continue
    return None, ""


MARGIN_COINS = {   # ارزهای تعهدی تاییدشده‌ی نوبیتکس (طبق خبرهای منتشرشده)؛ ممکن است عوض شده باشد
    "BTC", "ETH", "XRP", "DOGE", "ADA", "SOL", "SHIB", "CHZ", "ZEC", "XAUT",      # تا ضریب ۱۰
    "API3", "MAGIC", "RNDR", "DYDX", "LDO",                                          # ضریب ۵
}


CANDIDATES = ["BTC", "ETH", "USDT", "BNB", "XRP", "SOL", "ADA", "DOGE", "TRX", "AVAX", "LINK", "DOT", "LTC",
              "BCH", "NEAR", "UNI", "ATOM", "XLM", "ETC", "FIL", "APT", "SHIB", "TON", "AAVE", "ALGO", "ARB",
              "OP", "INJ", "SUI", "HBAR", "ICP", "MKR", "GRT", "SAND", "MANA", "AXS", "FTM", "EGLD", "THETA",
              "FLOW", "CHZ", "CRV", "SNX", "COMP", "1INCH", "LDO", "RUNE", "KAVA", "ZEC", "DASH", "EOS", "XTZ",
              "NEO", "IOTA", "ENJ", "BAT", "ZIL", "GALA", "APE", "DYDX", "IMX", "PEPE", "FLOKI", "WLD", "SEI",
              "TIA", "JUP", "ENS", "MASK", "ANKR", "LRC", "STORJ", "SXP", "CELR", "ONE", "QTUM", "WOO", "BLUR",
              "GMT", "TRB", "CVX", "RDNT", "STX", "PYTH", "ORDI", "NOT", "TAO", "FET", "RNDR", "AGIX", "OCEAN", "XAUT", "API3", "MAGIC"]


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


def get_ohlcv(ex, sym, tf="1d"):
    res, secs = {"1d": ("D", 86400), "4h": ("240", 14400), "1h": ("60", 3600)}[tf]
    df = nobitex_ohlcv(sym, res, secs)
    if df is not None and len(df) >= 250:
        return df
    return fetch_ohlcv(ex, sym, tf) if ex else None


def tv_reco(sym, gold=False, tf="1d"):
    """نظر تجمیعی TradingView (حدود ۲۶ اندیکاتور و میانگین متحرک) روی تایم‌فریم روزانه: -1 تا +1."""
    try:
        from tradingview_ta import TA_Handler, Interval
        h = TA_Handler(symbol="XAUUSD" if gold else f"{sym}USDT",
                       screener="forex" if gold else "crypto",
                       exchange="OANDA" if gold else "BINANCE",
                       interval={"1d": Interval.INTERVAL_1_DAY, "4h": Interval.INTERVAL_4_HOURS,
                                 "1h": Interval.INTERVAL_1_HOUR}[tf])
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
def decide(a, fund, news, tv=None, fg=None, ctx=None):
    total = 0.55 * a["tech"] + 0.30 * fund + 0.15 * news
    bt = a["bt"]
    agree = np.sign(a["d"]) == np.sign(a["w"])
    action = "BUY" if total >= BUY_THR else ("SELL" if total <= SELL_THR else "HOLD")
    note = ""
    if action == "BUY" and not a["info"]["uptrend"]:
        action, note = "HOLD", "قیمت در روند صعودی نیست یا در حال ریزش است؛ ارز در حال ریزش را نمی‌خریم"
    if action == "BUY" and fund <= -25:
        action, note = "HOLD", "فاندامنتال ضعیف است"
    if action == "BUY" and not bt["reliable"]:
        action, note = "HOLD", "سیگنال خرید ولی بک‌تست قابل اعتماد نیست"
    if action == "BUY" and not agree:
        action, note = "HOLD", "تایم‌فریم روزانه و هفتگی هم‌جهت نیستند"
    if action == "BUY" and tv is not None and tv < 0.5:
        action, note = "HOLD", "TradingView سیگنال خرید را تایید نکرد"
    if action == "BUY" and fg is not None and fg > 80:
        action, note = "HOLD", "بازار در طمع شدید است؛ ریسک اوج‌گیری بالاست"
    z = (ctx or {}).get("onchain_z")
    if action == "BUY" and z is not None and z > 1.0:
        action, note = "HOLD", "آنچین (CryptoQuant): ورود زیاد به صرافی‌ها = فشار فروش"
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


def decide_short(a, fund, news, tv=None, fg=None, ctx=None):
    """سیگنال شورت (فقط برای تب تعهدی). سخت‌گیرتر از خرید است."""
    total = 0.55 * a["tech"] + 0.30 * fund + 0.15 * news
    bt = a["bts"]
    agree = a["d"] < 0 and a["w"] < 0
    action, note = ("SHORT" if total <= SELL_THR else "HOLD"), ""
    if action == "SHORT" and not a["info"]["downtrend"]:
        action, note = "HOLD", "قیمت در روند نزولی مشخص نیست"
    if action == "SHORT" and fund >= 25:
        action, note = "HOLD", "فاندامنتال قوی است؛ شورت پرریسک است"
    if action == "SHORT" and not bt["reliable"]:
        action, note = "HOLD", "بک‌تست سیگنال شورت قابل اعتماد نیست"
    if action == "SHORT" and not agree:
        action, note = "HOLD", "تایم‌فریم روزانه و هفتگی هم‌جهت نیستند"
    if action == "SHORT" and tv is not None and tv > -0.5:
        action, note = "HOLD", "TradingView سیگنال فروش را تایید نکرد"
    if action == "SHORT" and fg is not None and fg < 20:
        action, note = "HOLD", "بازار در ترس شدید است؛ احتمال برگشت قیمت بالاست"
    z = (ctx or {}).get("onchain_z")
    if action == "SHORT" and z is not None and z < -1.0:
        action, note = "HOLD", "آنچین (CryptoQuant): خروج از صرافی‌ها = انباشت؛ شورت خطرناک است"
    conf = 0
    if bt["reliable"]:
        conf += 40 + min(20, (bt["win"] - 0.55) * 200)
    conf += 20 if agree else 0
    conf += 20 if (tv is not None and tv <= -0.5) else 0
    if tv is None:
        conf = min(100, conf * 100 / 80)
    p, r = a["price"], a["atr"]
    return dict(action=action, total=total, conf=round(conf), note=note,
                entry=p, stop=p + 2 * r, target=max(p - 3 * r, p * 0.05))


def margin_plan(capital_usd, risk_pct, entry, stop, side, lev_cap=3, max_share=0.20):
    """
    پوزیشن تعهدی: حجم بر اساس ریسک؛ اهرم طوری که قیمت لیکوئید (تقریبی) حداقل ۲ برابر دورتر از حد ضرر باشد.
    مارجین نگهداری حدود ۲۰٪ در نظر گرفته شده؛ عدد دقیق را در صرافی خودت ببین.
    """
    per = abs(entry - stop)
    if not per or not capital_usd:
        return None
    stop_frac = per / entry
    lev = int(max(1, min(lev_cap, math.floor(0.4 / stop_frac))))
    notional = capital_usd * risk_pct / 100 / per * entry
    margin = notional / lev
    if margin > capital_usd * max_share:
        margin = capital_usd * max_share
        notional = margin * lev
    qty = notional / entry
    liq = entry * (1 - 0.8 / lev) if side == "long" else entry * (1 + 0.8 / lev)
    return dict(lev=lev, notional=notional, margin=margin, qty=qty, liq=liq, loss=qty * per)


FEE_RT = 0.005    # کارمزد رفت‌وبرگشت (۰٫۵٪)؛ کارمزد واقعی صرافی خودت را در برنامه وارد کن
TF = {            # hours: طول هر کندل | up: تایم‌فریم بالاتر | hold: مدت نگهداری بک‌تست (تعداد کندل) | lag/tol: فیلتر ریزش
    "1h": dict(hours=1, up="4h", hold=12, lag=6, tol=0.02),
    "4h": dict(hours=4, up="1D", hold=6, lag=6, tol=0.04),
}


def analyze_tf(df, tf="1h", fee=FEE_RT):
    """تحلیل کوتاه‌مدت (ساعتی / چهارساعته). فقط روی کندل‌های بسته‌شده؛ بک‌تست بعد از کارمزد."""
    cfg = TF[tf]
    live = None
    if df is not None and len(df) >= 2:
        live = float(df.close.iloc[-1])
        last = df.index[-1]
        if getattr(last, "tzinfo", None) is not None:
            last = last.tz_convert("UTC").tz_localize(None)
        if last + pd.Timedelta(hours=cfg["hours"]) > pd.Timestamp.now("UTC").tz_localize(None):
            df = df.iloc[:-1]
    if df is None or len(df) < 250:
        return None
    hi = df.resample(cfg["up"]).agg({"open": "first", "high": "max", "low": "min",
                                     "close": "last", "volume": "sum"}).dropna()
    need = int(pd.Timedelta(cfg["up"]) / pd.Timedelta(hours=cfg["hours"]))
    if len(hi) and df.close.resample(cfg["up"]).count().iloc[-1] < need:
        hi = hi.iloc[:-1]                                         # کندل ناقص تایم‌فریم بالاتر حذف می‌شود
    d_score = tech_score(df).iloc[-1]
    w_score = tech_score(hi).iloc[-1] if len(hi) > 60 else 0
    c = df.close
    e20, e50, e200 = ema(c, 20).iloc[-1], ema(c, 50).iloc[-1], ema(c, 200).iloc[-1]
    macd = ema(c, 12) - ema(c, 26)
    hist = (macd - ema(macd, 9)).iloc[-1]
    info = dict(rsi=float(rsi(c).iloc[-1]), adx=float(adx(df).iloc[-1]),
                trend="صعودی" if e20 > e50 > e200 else ("نزولی" if e20 < e50 < e200 else "خنثی/مختلط"),
                macd="مثبت" if hist > 0 else "منفی",
                uptrend=bool(uptrend_series(df, cfg["lag"], cfg["tol"]).iloc[-1]),
                downtrend=bool(downtrend_series(df, cfg["lag"], cfg["tol"]).iloc[-1]))
    return dict(tech=0.6 * d_score + 0.4 * w_score, d=d_score, w=w_score, price=live, atr=atr(df).iloc[-1],
                bt=backtest(df, False, cfg["hold"], cfg["lag"], cfg["tol"], fee),
                bts=backtest(df, True, cfg["hold"], cfg["lag"], cfg["tol"], fee), info=info, tf=tf)


def decide_intraday(a, tv=None, fg=None, fee=FEE_RT, ctx=None):
    """سیگنال کوتاه‌مدت برای لانگ و شورت. حد ضرر ۱٫۵ ATR، هدف ۲٫۵ ATR؛ هدف باید حداقل ۴ برابر کارمزد باشد."""
    out = {}
    p, r = a["price"], a["atr"]
    for side in ("long", "short"):
        sh = side == "short"
        total = a["tech"]
        bt = a["bts"] if sh else a["bt"]
        ok_dir = total <= SELL_THR if sh else total >= BUY_THR
        trend_ok = a["info"]["downtrend"] if sh else a["info"]["uptrend"]
        agree = (a["d"] < 0 and a["w"] < 0) if sh else (a["d"] > 0 and a["w"] > 0)
        stop = p + 1.5 * r if sh else p - 1.5 * r
        target = max(p - 2.5 * r, p * 0.05) if sh else p + 2.5 * r
        move = abs(target - p) / p
        action, note = (("SHORT" if sh else "BUY") if ok_dir else "HOLD"), ""
        live_act = "SHORT" if sh else "BUY"
        if action == live_act and not trend_ok:
            action, note = "HOLD", "روند کوتاه‌مدت هم‌جهت نیست"
        if action == live_act and not bt["reliable"]:
            action, note = "HOLD", "بک‌تست (بعد از کارمزد) قابل اعتماد نیست"
        if action == live_act and not agree:
            action, note = "HOLD", "تایم‌فریم بالاتر هم‌جهت نیست"
        if action == live_act and move < 4 * fee:
            action, note = "HOLD", "سود احتمالی نسبت به کارمزد خیلی کم است"
        if action == live_act and tv is not None and ((tv > -0.5) if sh else (tv < 0.5)):
            action, note = "HOLD", "TradingView تایید نکرد"
        if action == live_act and fg is not None and ((fg < 20) if sh else (fg > 80)):
            action, note = "HOLD", "حال و هوای کل بازار (ترس و طمع) مناسب نیست"
        c = ctx or {}
        if action == live_act and c.get("event"):
            action, note = "HOLD", c["event"] + "؛ ورود جدید ممنوع"
        f = c.get("funding")
        if action == live_act and f is not None and ((f < -0.0003) if sh else (f > 0.0005)):
            action, note = "HOLD", ("فاندینگ خیلی منفی: ازدحام شورت‌ها" if sh else "فاندینگ بالا: ازدحام لانگ‌ها")
        z = c.get("onchain_z")
        if action == live_act and z is not None and ((z < -1.0) if sh else (z > 1.0)):
            action, note = "HOLD", "آنچین (CryptoQuant) خلاف جهت سیگنال است"
        conf = 0
        if bt["reliable"]:
            conf += 40 + min(20, (bt["win"] - 0.55) * 200)
        conf += 20 if agree else 0
        conf += 20 if (tv is not None and ((tv <= -0.5) if sh else (tv >= 0.5))) else 0
        if tv is None:
            conf = min(100, conf * 100 / 80)
        out[side] = dict(action=action, total=total, conf=round(conf), note=note, entry=p, stop=stop,
                         target=target, net=move - fee)
    return out


def _mdd(eq):
    peak = np.maximum.accumulate(eq)
    return float((eq / peak - 1).min())


def strategy_backtest(df, fee=FEE_RT / 2, warm=200):
    """آزمون چند استراتژی کلاسیک روند و مومنتوم روی کندل‌های روزانه (فقط خرید، سیگنال امروز با قیمت فردا اجرا می‌شود)."""
    if df is None or len(df) < warm + 150:
        return []
    c = df.close.astype(float).reset_index(drop=True)
    ret = c.pct_change().fillna(0)
    ema50, ema200, sma200 = ema(c, 50), ema(c, 200), c.rolling(200).mean()
    carr = c.values
    hi55 = c.shift(1).rolling(55).max().values
    lo20 = c.shift(1).rolling(20).min().values
    pos, cur = [], 0.0
    for i in range(len(c)):
        if cur == 0 and carr[i] > hi55[i]:
            cur = 1.0
        elif cur == 1 and carr[i] < lo20[i]:
            cur = 0.0
        pos.append(cur)
    sigs = {
        "خرید و نگهداری": pd.Series(1.0, index=c.index),
        "بالای میانگین ۲۰۰ روزه": (c > sma200).astype(float),
        "تقاطع EMA ۵۰/۲۰۰": (ema50 > ema200).astype(float),
        "مومنتوم ۹۰ روزه مثبت": ((c / c.shift(90) - 1) > 0).astype(float),
        "شکست دانچیان ۵۵/۲۰": pd.Series(pos, index=c.index),
    }
    out = []
    for name, sg in sigs.items():
        p = sg.shift(1).fillna(0.0)
        turn = p.diff().abs().fillna(p.abs())
        r = (p * ret - turn * fee).iloc[warm:]
        eq = (1 + r).cumprod().values
        pw = p.iloc[warm:]
        entries = int(((pw.diff() > 0) & (pw == 1)).sum() + (1 if pw.iloc[0] == 1 else 0))
        out.append(dict(name=name, total=float(eq[-1] - 1), mdd=_mdd(eq), trades=entries, exposure=float(pw.mean()),
                        days=int(len(pw))))
    return out


def _soft_warns(a, side, tv, fg, ctx, intraday=False):
    """تاییدهای ثانویه‌ای که ناقص‌اند (برای «فرصت احتمالی»)."""
    sh = side == "short"
    bt = a["bts"] if sh else a["bt"]
    w = []
    if not bt["reliable"]:
        w.append("بک‌تست این ارز هنوز قابل اعتماد نیست")
    if tv is not None and ((tv > -0.5) if sh else (tv < 0.5)):
        w.append("TradingView تایید نکرده")
    if fg is not None and ((fg < 20) if sh else (fg > 80)):
        w.append("ترس و طمع خلاف جهت است")
    c = ctx or {}
    z = c.get("onchain_z")
    if z is not None and ((z < -1.0) if sh else (z > 1.0)):
        w.append("آنچین خلاف جهت است")
    f = c.get("funding")
    if intraday and f is not None and ((f < -0.0003) if sh else (f > 0.0005)):
        w.append("فاندینگ نشان‌دهنده‌ی ازدحام است")
    return w


def _relax(a):
    return dict(a, bt=dict(a["bt"], reliable=True), bts=dict(a["bts"], reliable=True))


def relaxed_daily(a, fund, news, tv=None, fg=None, ctx=None):
    """فرصت احتمالی روزانه: فیلترهای اصلی (روند، فاندامنتال، هم‌جهتی، آستانه‌ی امتیاز) برقرارند ولی بعضی تاییدهای ثانویه ناقص است."""
    a2, out = _relax(a), {}
    d = decide(a2, fund, news, None, None, None)
    if d["action"] == "BUY":
        w = _soft_warns(a, "long", tv, fg, ctx)
        out["long"] = dict(d, warns=w, conf=max(20, 60 - 10 * len(w)))
    s = decide_short(a2, fund, news, None, None, None)
    if s["action"] == "SHORT":
        w = _soft_warns(a, "short", tv, fg, ctx)
        out["short"] = dict(s, warns=w, conf=max(20, 60 - 10 * len(w)))
    return out


def relaxed_intraday(a, tv=None, fg=None, fee=FEE_RT, ctx=None):
    a2, out = _relax(a), {}
    d = decide_intraday(a2, None, None, fee, {"event": (ctx or {}).get("event")})
    for side, sg in d.items():
        if sg["action"] != "HOLD":
            w = _soft_warns(a, side, tv, fg, ctx, intraday=True)
            out[side] = dict(sg, warns=w, conf=max(20, 60 - 10 * len(w)))
    return out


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

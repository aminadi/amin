"""
دستیار تحلیل بازار — نسخه‌ی موبایل‌محور و کاملاً فارسی (راست‌چین)
اجرا:  streamlit run app.py     (کنار فایل crypto_analyzer.py)
"""
import base64
import datetime as dt
import html
import json
import time
import zlib
import streamlit as st
import crypto_analyzer as ca


st.set_page_config(page_title="دستیار تحلیل بازار", page_icon="📊", layout="centered",
                   initial_sidebar_state="collapsed")

_NEED = ["macro_mood", "analyze_tf", "decide_intraday", "margin_plan", "MARGIN_COINS", "events_ahead",
         "cq_onchain", "funding_rate", "news_hits", "dev_data", "fund_analysis",
         "relaxed_daily", "relaxed_intraday", "strategy_backtest"]
_MISSING = [x for x in _NEED if not hasattr(ca, x)]
if _MISSING:
    st.error("فایل crypto_analyzer.py در GitHub قدیمی است. نسخه‌ی جدید را هم‌راه app.py آپلود و Commit کن، "
             "بعد در برنامه Reboot app را بزن. (چیزهای گمشده: " + "، ".join(_MISSING) + ")")
    st.stop()

CSS = """
<style>
@import url('https://cdn.jsdelivr.net/gh/rastikerdar/vazirmatn@v33.003/Vazirmatn-font-face.css');
.stApp { direction: rtl; font-family: Vazirmatn, "Geeza Pro", Tahoma, system-ui, sans-serif; }
.stApp label, .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp li, .stApp button, .stApp summary,
.stApp [data-testid="stMarkdownContainer"] { font-family: Vazirmatn, "Geeza Pro", Tahoma, system-ui, sans-serif; text-align: right; line-height: 1.9; }
[data-testid="stSlider"] { direction: ltr; }
[data-testid="stSlider"] label { direction: rtl; text-align: right; width: 100%; }
[data-testid="stExpander"] summary { direction: rtl; font-weight: 700; }
[data-testid="stExpander"] { border-radius: 16px; border: 1px solid rgba(128,128,128,.25) !important; overflow: hidden; margin: 8px 0; }
[data-baseweb="tab-list"] { direction: rtl; gap: 4px; }
button[role="tab"] { font-weight: 700; padding: 8px 12px; }
button[kind="primary"], button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(135deg,#4f46e5,#7c3aed) !important; border: none !important; border-radius: 14px !important;
  padding: .7rem 1rem !important; font-weight: 800 !important; font-size: 1.05rem !important; color: #fff !important; box-shadow: 0 6px 18px rgba(79,70,229,.35); }
#MainMenu, footer, [data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none !important; }
.block-container { padding: 1rem 0.9rem 3rem; max-width: 720px; }
h4 { margin: 18px 0 4px; }
.hero { background: linear-gradient(135deg,#4f46e5 0%,#7c3aed 60%,#db2777 130%); color:#fff; border-radius:22px; padding:20px 18px 16px; margin-bottom:14px; box-shadow:0 10px 28px rgba(79,70,229,.30); }
.hero b { font-size:1.45rem; display:block; margin-bottom:6px; }
.hero span { opacity:.95; font-size:.92rem; line-height:1.9; display:block; }
.hero .tags { margin-top:10px; display:flex; flex-wrap:wrap; gap:6px; }
.hero .tags i { font-style:normal; background:rgba(255,255,255,.18); border-radius:999px; padding:2px 10px; font-size:.78rem; }
.chips { display:flex; flex-wrap:wrap; gap:6px; margin:6px 0 10px; }
.chips span { background:rgba(128,128,128,.12); border-radius:999px; padding:3px 11px; font-size:.78rem; }
.tiles { display:flex; gap:8px; margin:10px 0; }
.tile { flex:1; text-align:center; border-radius:16px; padding:12px 4px; border:1px solid rgba(128,128,128,.22); }
.tile b { display:block; font-size:1.7rem; line-height:1.3; }
.tile small { opacity:.85; }
.tile.buy { background:rgba(34,197,94,.14); } .tile.hold { background:rgba(128,128,128,.10); } .tile.sell { background:rgba(239,68,68,.14); }
.card { border:1px solid rgba(128,128,128,.25); background:rgba(128,128,128,.05); border-radius:18px; padding:14px 14px 12px; margin:12px 0; box-shadow:0 2px 12px rgba(0,0,0,.05); }
.card.buy { border-color:rgba(34,197,94,.6); background:rgba(34,197,94,.05); }
.top { display:flex; justify-content:space-between; align-items:center; }
.name { font-size:1.3rem; font-weight:800; }
.pill { display:inline-block; padding:2px 12px; border-radius:999px; font-weight:700; font-size:.85rem; }
.pill.buy { background:#dcfce7; color:#166534; } .pill.sell { background:#fee2e2; color:#991b1b; } .pill.hold { background:#e5e7eb; color:#374151; }
.conf { display:flex; align-items:center; gap:8px; margin:10px 0 6px; font-size:.82rem; }
.bar { flex:1; height:8px; background:rgba(128,128,128,.25); border-radius:99px; overflow:hidden; }
.bar i { display:block; height:100%; background:linear-gradient(90deg,#22c55e,#16a34a); }
.grid { display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:8px; }
.grid div { background:rgba(128,128,128,.09); border-radius:12px; padding:8px 10px; }
.grid small { display:block; opacity:.75; font-size:.76rem; line-height:1.6; }
.grid b { font-size:1.02rem; } .grid em { display:block; font-style:normal; font-size:.76rem; opacity:.75; }
.pos { color:#16a34a; } .neg { color:#dc2626; }
.why { margin-top:10px; font-size:.8rem; opacity:.85; line-height:1.9; }
.note { background:#fef9c3; color:#713f12; border-radius:14px; padding:10px 14px; margin:10px 0; font-size:.9rem; line-height:1.9; }
.tip { background:rgba(79,70,229,.10); border-radius:14px; padding:10px 14px; margin:10px 0; font-size:.88rem; line-height:1.9; }
.step { display:flex; gap:10px; align-items:flex-start; margin:8px 0; line-height:1.8; }
.step i { background:linear-gradient(135deg,#4f46e5,#7c3aed); color:#fff; border-radius:50%; min-width:26px; height:26px; text-align:center; font-style:normal; line-height:26px; font-size:.85rem; }
.rowl { display:flex; flex-wrap:wrap; justify-content:space-between; gap:6px; padding:8px 2px; border-bottom:1px solid rgba(128,128,128,.2); font-size:.9rem; }
.rowl small { width:100%; opacity:.7; }
.kv { display:flex; justify-content:space-between; gap:10px; padding:9px 2px; border-bottom:1px solid rgba(128,128,128,.2); font-size:.9rem; }
.kv small { display:block; opacity:.65; font-size:.74rem; }
.term { padding:9px 2px; border-bottom:1px solid rgba(128,128,128,.2); }
.term b { display:block; } .term span { font-size:.86rem; opacity:.88; line-height:1.9; }
.term em { font-style:normal; opacity:.6; font-size:.78rem; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ==== HTML BUILDERS START ====
FA = str.maketrans("0123456789.,", "۰۱۲۳۴۵۶۷۸۹٫٬")
LABEL = {"BUY": ("خرید", "buy"), "SELL": ("فروش / خروج", "sell"), "HOLD": ("صبر", "hold"),
         "SHORT": ("شورت", "sell")}
SIDE = {"spot": "اسپات", "long": "لانگ تعهدی", "short": "شورت تعهدی"}
FGFA = {"Extreme Fear": "ترس شدید", "Fear": "ترس", "Neutral": "خنثی", "Greed": "طمع", "Extreme Greed": "طمع شدید"}
TVTXT = {1: "خرید قوی", 0.5: "خرید", 0: "خنثی", -0.5: "فروش", -1: "فروش قوی"}


def esc(x):
    return html.escape(str(x))


def fa(x):
    return str(x).translate(FA)


def ltr(s):
    return f'<span dir="ltr">{s}</span>'


def num(x):
    if x is None or x != x:
        return "—"
    a = abs(x)
    s = f"{x:,.0f}" if a >= 1000 else (f"{x:,.2f}" if a >= 1 else f"{x:.4f}")
    return ltr(fa(s))


def qnum(x):
    s = f"{x:,.0f}" if x >= 1000 else (f"{x:,.2f}" if x >= 1 else (f"{x:.4f}" if x >= 0.01 else f"{x:.6f}"))
    return ltr(fa(s))


def pct(x, sign=True):
    return ltr(fa(f"{x:+.1f}" if sign else f"{x:.1f}") + "٪")


def money(x, usd):
    if usd:
        return num(x * usd) + " تومان"
    return ltr(fa(f"{x:,.4f}" if x < 1 else f"{x:,.2f}")) + " $"


def why(r):
    i = r["info"]
    p = [f"روند {i['trend']}", f"RSI {fa(round(i['rsi']))}", f"MACD {i['macd']}"]
    if r["n"] >= 8:
        p.append(f"بک‌تست: {fa(round(r['win'] * 100))}٪ موفق از {fa(r['n'])} سیگنال")
    if r.get("fscore") is not None:
        p.append(f"فاندامنتال {fa(round(r['fscore']))}")
    if r["tv"] is not None:
        p.append("TradingView: " + TVTXT[r["tv"]])
    return " · ".join(p)


def pill(action):
    t, c = LABEL[action]
    return f'<span class="pill {c}">{t}</span>'


def buy_card(r, usd, cap_usd):
    e = r["entry"]
    return (
        f'<div class="card buy"><div class="top"><span class="name">{esc(r["asset"])}</span>{pill("BUY")}</div>'
        f'<div class="conf"><div class="bar"><i style="width:{min(100, int(r["conf"]))}%"></i></div>'
        f'<span>اطمینان {fa(int(r["conf"]))}٪</span></div>'
        f'<div class="tip" style="margin:8px 0">✅ پیشنهاد: حدود <b>{qnum(r["qty"])} واحد {esc(r["asset"])}</b> بخر '
        f'(معادل {num(r["value"] * usd)} تومان)</div>'
        f'<div class="grid">'
        f'<div><small>🔢 تعداد واحد برای خرید</small><b>{qnum(r["qty"])}</b><em>مبلغ ورود ÷ قیمت</em></div>'
        f'<div><small>💰 مبلغ ورود (تومان)</small><b>{num(r["value"] * usd)}</b><em>{pct(r["value"] / cap_usd * 100, False)} از سرمایه</em></div>'
        f'<div><small>قیمت فعلی هر واحد (تومان)</small><b>{num(r["price"] * usd)}</b></div>'
        f'<div><small>🛑 حد ضرر (تومان)</small><b class="neg">{num(r["stop"] * usd)}</b><em>{pct((r["stop"] / e - 1) * 100)}</em></div>'
        f'<div><small>🎯 هدف (تومان)</small><b class="pos">{num(r["target"] * usd)}</b><em>{pct((r["target"] / e - 1) * 100)}</em></div>'
        f'<div><small>⚠️ حداکثر زیان (تومان)</small><b class="neg">{num(r["loss"] * usd)}</b><em>{pct(r["loss"] / cap_usd * 100, False)} از کل سرمایه</em></div>'
        f'</div><div class="why">💡 «مبلغ ورود» یعنی پولی که برای خرید این ارز خرج می‌کنی؛ طوری حساب شده که اگر حد ضرر خورد، '
        f'فقط «حداکثر زیان» بالا را از دست بدهی. {esc(why(r))}</div></div>')


def margin_card(r, side, sg, pl, usd, cap_usd):
    cls = "buy" if side == "long" else "sell"
    word = "لانگ" if side == "long" else "شورت"
    e = sg["entry"]
    return (
        f'<div class="card {cls}"><div class="top"><span class="name">{esc(r["asset"])}</span>'
        f'<span class="pill {cls}">{word} · اهرم {fa(int(pl["lev"]))}×</span></div>'
        f'<div class="conf"><div class="bar"><i style="width:{min(100, int(sg["conf"]))}%"></i></div>'
        f'<span>اطمینان {fa(int(sg["conf"]))}٪</span></div>'
        f'<div class="tip" style="margin:8px 0">✅ پیشنهاد: پوزیشن <b>{word}</b> به ارزش {num(pl["notional"] * usd)} تومان '
        f'(حدود {qnum(pl["qty"])} واحد {esc(r["asset"])}) با اهرم {fa(int(pl["lev"]))}×؛ مارجین لازم {num(pl["margin"] * usd)} تومان</div>'
        f'<div class="grid">'
        f'<div><small>قیمت ورود (تومان)</small><b>{num(e * usd)}</b></div>'
        f'<div><small>💰 مارجین (وثیقه) (تومان)</small><b>{num(pl["margin"] * usd)}</b><em>{pct(pl["margin"] / cap_usd * 100, False)} از سرمایه</em></div>'
        f'<div><small>🛑 حد ضرر (تومان)</small><b class="neg">{num(sg["stop"] * usd)}</b><em>{pct((sg["stop"] / e - 1) * 100)}</em></div>'
        f'<div><small>🎯 هدف (تومان)</small><b class="pos">{num(sg["target"] * usd)}</b><em>{pct((sg["target"] / e - 1) * 100)}</em></div>'
        f'<div><small>☠️ قیمت لیکوئید (تقریبی)</small><b class="neg">{num(pl["liq"] * usd)}</b><em>{pct((pl["liq"] / e - 1) * 100)}</em></div>'
        f'<div><small>⚠️ حداکثر زیان (تومان)</small><b class="neg">{num(pl["loss"] * usd)}</b><em>{pct(pl["loss"] / cap_usd * 100, False)} از کل سرمایه</em></div>'
        f'</div><div class="why">💡 حد ضرر عمداً خیلی زودتر از قیمت لیکوئید فعال می‌شود. قیمت لیکوئید تقریبی است؛ '
        f'عدد دقیق را در صرافی خودت ببین و حد ضرر را همان لحظه ثبت کن. {esc(why(r))}</div></div>')


def trade_card(t, cur, usd, sig=None):
    side = t.get("sd", "spot")
    e, s, tg, q = t["e"], t["s"], t["t"], t["q"]
    lev = t.get("lv", 1) or 1
    sgn = -1 if side == "short" else 1
    status, cls, pnl, prog = "قیمت هنوز به‌روز نشده (دکمه‌ی «به‌روزرسانی قیمت‌ها» را بزن)", "hold", None, 0
    if cur:
        pnl = sgn * (cur / e - 1) * 100
        prog = max(0, min(100, (cur - s) / (tg - s) * 100)) if tg != s else 0
        hit_stop = cur >= s if side == "short" else cur <= s
        hit_tg = cur <= tg if side == "short" else cur >= tg
        lq = t.get("lq")
        near_liq = bool(lq) and ((side == "long" and cur <= lq * 1.1) or (side == "short" and cur >= lq * 0.9))
        if near_liq:
            status, cls = "🚨 نزدیک قیمت لیکوئید است! همین حالا بررسی کن", "sell"
        elif hit_stop:
            status, cls = "🛑 به حد ضرر رسید؛ طبق برنامه ببند", "sell"
        elif hit_tg:
            status, cls = "🎯 به هدف رسید؛ سود را بردار", "buy"
        else:
            status, cls = "در جریان ✅", "hold"
    warn = ""
    if sig == "SELL" and side in ("spot", "long"):
        warn = "⚠️ آخرین تحلیل برای این ارز «فروش / خروج» است؛ به خروج فکر کن."
    if sig == "BUY" and side == "short":
        warn = "⚠️ آخرین تحلیل برای این ارز «خرید» است؛ شورت را با احتیاط نگه دار."
    box = "note" if cls == "sell" else "tip"
    pcls = "sell" if side == "short" else "buy"
    label = SIDE[side] + (f" · اهرم {fa(int(lev))}×" if side != "spot" else "")
    pnl_txt = "—" if pnl is None else pct(pnl) + (f" (با اهرم {pct(pnl * lev)})" if side != "spot" else "")
    pnl_cls = "" if pnl is None else ("pos" if pnl >= 0 else "neg")
    return (
        f'<div class="card"><div class="top"><span class="name">{esc(t["a"])}</span><span class="pill {pcls}">{label}</span></div>'
        f'<div class="{box}" style="margin:8px 0">{status}</div>'
        + (f'<div class="note" style="margin:6px 0">{warn}</div>' if warn else "")
        + f'<div class="conf"><span>حد ضرر</span><div class="bar"><i style="width:{int(prog)}%"></i></div><span>هدف</span></div>'
        f'<div class="grid">'
        f'<div><small>قیمت ورود</small><b>{money(e, usd)}</b></div>'
        f'<div><small>قیمت فعلی</small><b>{money(cur, usd) if cur else "—"}</b></div>'
        f'<div><small>سود / زیان</small><b class="{pnl_cls}">{pnl_txt}</b></div>'
        f'<div><small>تعداد واحد</small><b>{qnum(q)}</b><em>ثبت: {fa(esc(t.get("d", "")))}</em></div>'
        f'<div><small>🛑 حد ضرر</small><b class="neg">{money(s, usd)}</b></div>'
        f'<div><small>🎯 هدف</small><b class="pos">{money(tg, usd)}</b></div>'
        f'</div></div>')


def list_row(r, usd):
    note = f'<small>{esc(r["note"])}</small>' if r["note"] else ""
    return (f'<div class="rowl"><b>{esc(r["asset"])}</b>{pill(r["action"])}'
            f'<span>امتیاز {ltr(fa(round(r["score"])))}</span><span>{num(r["price"] * usd)} تومان</span>{note}</div>')


def news_html(r):
    items = r.get("news_items") or []
    return "".join(f'<div class="term"><span>📰 {esc(t)} <em>({fa(int(a))} ساعت پیش)</em></span></div>' for t, a in items)


def proj_html(r):
    p = r.get("proj")
    if not p:
        return ""
    bits = []
    if p.get("cats"):
        bits.append("دسته: " + "، ".join(esc(c) for c in p["cats"]))
    if p.get("genesis"):
        bits.append("سال شروع: " + fa(esc(str(p["genesis"])[:4])))
    if p.get("twitter"):
        bits.append("فالوور توییتر: " + fa(f"{int(p['twitter']):,}"))
    if p.get("github"):
        bits.append("گیت‌هاب: " + esc(p["github"].replace("https://", "")))
    if p.get("home"):
        bits.append("سایت: " + esc(p["home"].replace("https://", "").replace("http://", "")[:40]))
    out = '<div class="kv"><span>اطلاعات پروژه<small>از CoinGecko، فقط برای کاندیدها</small></span><b></b></div>'
    out += "".join(f'<div class="term"><span>• {b}</span></div>' for b in bits)
    if p.get("desc"):
        out += (f'<div class="term"><span dir="ltr" style="display:block;text-align:left">{esc(p["desc"])}</span>'
                f'<em>(توضیح انگلیسی پروژه)</em></div>')
    return out


def kv(label, hint, value):
    return f'<div class="kv"><span>{label}<small>{hint}</small></span><b>{value}</b></div>'


def detail_card(r):
    i = r["info"]
    adx_t = "قوی" if i["adx"] >= 25 else "ضعیف"
    rsi_t = "اشباع خرید" if i["rsi"] > 70 else ("اشباع فروش" if i["rsi"] < 30 else "عادی")
    if r["n"] >= 8:
        bt = f'{fa(round(r["win"] * 100))}٪ موفق از {fa(r["n"])} سیگنال — ' + ("✅ قابل اعتماد" if r["reliable"] else "❌ قابل اعتماد نیست")
    else:
        bt = "سابقه‌ی کافی نیست"
    note = f'<div class="note">⚠️ {esc(r["note"])}</div>' if r["note"] else ""
    sh = r.get("short") or {}
    short_line = ""
    if sh.get("action") == "SHORT":
        short_line = kv("شورت تعهدی", "فقط برای معامله‌ی اهرمی", "✅ سیگنال دارد")
    elif sh.get("note"):
        short_line = kv("شورت تعهدی", "فقط برای معامله‌ی اهرمی", esc(sh["note"]))
    fnotes = "".join(f'<div class="term"><span>• {esc(fa(n))}</span></div>' for n in r.get("fnotes", []))
    return (
        f'<div class="card"><div class="top"><span class="name">{esc(r["asset"])}</span>{pill(r["action"])}</div>{note}'
        + kv("روند", "میانگین‌های ۲۰ / ۵۰ / ۲۰۰ روزه", i["trend"])
        + kv("قدرت روند (ADX)", "زیر ۲۰ یعنی روند ضعیف", f'{ltr(fa(round(i["adx"])))} ({adx_t})')
        + kv("RSI", "بالای ۷۰ زیاد بالا رفته، زیر ۳۰ زیاد پایین آمده", f'{ltr(fa(round(i["rsi"])))} ({rsi_t})')
        + kv("MACD", "جهت و شتاب روند", i["macd"])
        + kv("امتیاز روزانه / هفتگی", "از منفی ۱۰۰ تا مثبت ۱۰۰", ltr(fa(round(r["dscore"])) + " / " + fa(round(r["wscore"]))))
        + kv("نظر TradingView", "جمع‌بندی ۲۶ اندیکاتور", "نامشخص" if r["tv"] is None else TVTXT[r["tv"]])
        + kv("بک‌تست", "عملکرد همین سیگنال در گذشته‌ی همین ارز", bt)
        + kv("فاندامنتال", "نقدشوندگی، رقیق‌شدن، اندازه، TVL، توسعه‌دهنده (از منفی ۱۰۰ تا ۱۰۰)", ltr(fa(round(r.get("fscore", 0)))))
        + fnotes
        + kv("اخبار مرتبط", "تعداد تیترهای پیداشده", fa(r["news"]))
        + news_html(r)
        + (kv("آنچین (CryptoQuant)", "مثبت = ورود به صرافی‌ها = فشار فروش", ltr(fa(f"{r['onz']:+.2f}"))) if r.get("onz") is not None else "")
        + proj_html(r)
        + short_line
        + '</div>')
def plan_alloc(risk, goal, exp, regime):
    """تقسیم سرمایه به چهار بخش بر اساس ریسک‌پذیری، افق، تجربه و وضعیت بازار (چارچوب عمومی، نه توصیه‌ی شخصی)."""
    base = {"محتاط": (35, 45, 20, 0), "متعادل": (20, 35, 30, 15), "جسور": (10, 30, 40, 20)}[risk]
    cash, core, swing, short = [float(x) for x in base]
    if goal.startswith("بلندمدت"):
        core += swing * 0.5 + short
        swing *= 0.5
        short = 0.0
    elif goal.startswith("سوینگ"):
        swing += core * 0.4
        core *= 0.6
    if exp == "مبتدی":
        cash += short
        short = 0.0
    elif exp == "متوسط" and short > 10:
        swing += short - 10
        short = 10.0
    mv = {"bear": 0.5, "neutral": 0.2}.get(regime, 0.0)
    moved = (swing + short) * mv
    cash += moved
    swing *= 1 - mv
    short *= 1 - mv
    ints = [int(round(v)) for v in (cash, core, swing, short)]
    ints[0] += 100 - sum(ints)
    return dict(zip(["cash", "core", "swing", "short"], ints))


BUCKETS = [("cash", "🛡", "ذخیره‌ی نقد و پایدار"), ("core", "🏛", "هسته‌ی بلندمدت (BTC و ETH)"),
           ("swing", "📈", "معاملات سوینگ (سیگنال‌های برنامه)"), ("short", "⚡", "کوتاه‌مدت و تعهدی")]


def alloc_html(plan, capital):
    cells = "".join(
        f'<div><small>{ic} {nm}</small><b>{fa(plan[k])}٪</b><em>{num(capital * plan[k] / 100)} تومان</em></div>'
        for k, ic, nm in BUCKETS)
    return f'<div class="card"><div class="grid">{cells}</div></div>'


def strat_table(results, title):
    if not results:
        return f'<div class="note">داده‌ی کافی برای {esc(title)} نبود.</div>'
    rows = "".join(
        f'<div class="rowl"><b>{esc(r["name"])}</b><span class="{"pos" if r["total"] >= 0 else "neg"}">بازده {pct(r["total"] * 100)}</span>'
        f'<span class="neg">بیشترین افت {pct(r["mdd"] * 100, False)}</span>'
        f'<small>{fa(r["trades"])} ورود · حضور در بازار {fa(round(r["exposure"] * 100))}٪ · {fa(r["days"])} روز</small></div>'
        for r in results)
    return f'<div class="card"><b>{esc(title)}</b>{rows}</div>'

def dir_label(t):
    return ("🟢 صعودی قوی" if t >= 30 else "🟢 کمی صعودی" if t >= 10 else "⚪ رنج" if t > -10
            else "🔴 کمی نزولی" if t > -30 else "🔴 نزولی قوی")


def map_row(asset, tech, long_txt, short_txt, trig=""):
    return (f'<div class="rowl"><b>{esc(asset)}</b><span>{dir_label(tech)}</span><span>امتیاز {ltr(fa(round(tech)))}</span>'
            f'<small>📈 لانگ: {esc(long_txt)} · 📉 شورت: {esc(short_txt)}</small>' + (f'<small>{trig}</small>' if trig else "") + '</div>')


def soft_note(warns):
    w = "؛ ".join(esc(x) for x in warns) if warns else "بعضی تاییدهای ثانویه"
    return (f'<div class="note">💡 <b>فرصت احتمالی (تایید ناقص):</b> {w}. حجم نصف شده؛ '
            f'فقط اگر خودت قبول داری و با حد ضرر وارد شو.</div>')


def make_strategy_plans(rows, cap_usd, risk_pct, max_share, bucket_usd, maxpos, position, top=4):
    """برای هر استراتژی سوینگ، ارزها با قیمت ورود، حد ضرر، هدف/خروج و مبلغ (به دلار)."""
    plans = {"trend": [], "breakout": [], "pullback": [], "momentum": []}

    def add(key, r, kind, entry, stop, target, exit_lv, rank):
        if entry <= 0 or stop <= 0 or stop >= entry:
            return
        q, v, l = position(cap_usd, risk_pct, entry, stop, max_share)
        cap = bucket_usd / max(maxpos, 1)
        if v > cap > 0:
            k = cap / v
            q, v, l = q * k, v * k, l * k
        plans[key].append(dict(asset=r["asset"], kind=kind, entry=entry, stop=stop, target=target, exit_lv=exit_lv,
                               qty=q, value=v, loss=l, rank=rank))

    for r in rows:
        lv = r.get("lv") or {}
        atr_ = r.get("atr") or 0
        if not lv or not atr_ or r["asset"] == "طلا":
            continue
        p = r["price"]
        above200 = p > lv["ema200"]
        rsi_ = r["info"]["rsi"]
        if r["info"].get("uptrend") and r.get("fscore", 0) > -25:
            add("trend", r, "خرید الان", p, p - 2.5 * atr_, p + 4 * atr_, lv["ema50"], r["dscore"] + r["wscore"])
        if above200 and lv["ema50"] > lv["ema200"] and p >= lv["hi55"] * 0.97:
            entry = max(p, lv["hi55"] * 1.001)
            kind = "سفارش شرطی: بخر اگر قیمت از قله‌ی ۵۵ روزه گذشت" if p < lv["hi55"] else "شکست انجام شده؛ خرید الان"
            add("breakout", r, kind, entry, entry - 2 * atr_, entry + 4 * atr_, lv["lo20"], -abs(lv["hi55"] / p - 1))
        if above200 and lv["ema50"] > lv["ema200"] and rsi_ < 55:
            entry = lv["ema20"] if p > lv["ema20"] * 1.01 else p
            kind = "سفارش خرید محدود روی EMA ۲۰" if entry < p else "خرید الان (اصلاح انجام شده)"
            stop = min(lv["lo10"], entry - 1.5 * atr_)
            add("pullback", r, kind, entry, stop, max(lv["hi20"], entry + 2.5 * atr_), stop, -rsi_)
        if above200 and lv.get("ret90") is not None and lv["ret90"] > 0:
            add("momentum", r, "خرید الان؛ بازبینی ماهانه", p, p - 3 * atr_, None, lv["ema200"], lv["ret90"])
    return {k: sorted(v, key=lambda x: -x["rank"])[:top] for k, v in plans.items()}


def plan_html(items, usd, key):
    exit_txt = {"trend": "خروج: اگر زیر EMA ۵۰ بسته شد", "breakout": "خروج: اگر زیر کف ۲۰ روزه بسته شد",
                "pullback": "خروج: همان حد ضرر", "momentum": "خروج: اگر زیر EMA ۲۰۰ رفت یا بازده ۹۰ روزه منفی شد"}[key]
    rows = []
    for it in items:
        tg = f'<span class="pos">هدف {num(it["target"] * usd)}</span>' if it["target"] else '<span>هدف ثابت ندارد</span>'
        rows.append(
            f'<div class="rowl"><b>{esc(it["asset"])}</b><span>{esc(it["kind"])}</span>'
            f'<span>قیمت ورود {num(it["entry"] * usd)}</span><span class="neg">حد ضرر {num(it["stop"] * usd)}</span>{tg}'
            f'<span>مبلغ {num(it["value"] * usd)} تومان</span>'
            f'<small>{qnum(it["qty"])} واحد · حداکثر زیان {num(it["loss"] * usd)} تومان · {exit_txt} ({num(it["exit_lv"] * usd)})</small></div>')
    return '<div class="card">' + "".join(rows) + "</div>"

# ==== HTML BUILDERS END ====


def event_banner(hours=48):
    ev = ca.events_ahead(hours=hours)
    if not ev:
        return ""
    rows = []
    for nme, w, h in ev[:3]:
        t = w + dt.timedelta(hours=3, minutes=30)
        left = f"تا {fa(int(h))} ساعت دیگر" if h >= 0 else "تازه برگزار شده"
        rows.append(f"• {esc(nme)} — {fa(t.strftime('%Y-%m-%d %H:%M'))} به وقت تهران ({left})")
    return ('<div class="note">📅 <b>رویدادهای مهم پیش رو:</b><br>' + "<br>".join(rows) +
            '<br>نزدیک این رویدادها نوسان شدید و ناگهانی است؛ ورود جدید (به‌خصوص کوتاه‌مدت و تعهدی) پرخطر است و ابزار در آن بازه '
            'سیگنال کوتاه‌مدت و تعهدی جدید نمی‌دهد.</div>')


# ---------------------- ذخیره‌ی معاملات (در لینک برنامه، فقط روی گوشی خودت) ----------------------
def enc_trades(tr):
    raw = json.dumps(tr, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return base64.urlsafe_b64encode(zlib.compress(raw)).decode()


def dec_trades(v):
    try:
        out = json.loads(zlib.decompress(base64.urlsafe_b64decode(v.encode())).decode("utf-8"))
        return out if isinstance(out, list) else []
    except Exception:
        return []


def save_trades():
    tr = st.session_state.get("trades", [])
    try:
        if tr:
            st.query_params["t"] = enc_trades(tr)
        elif "t" in st.query_params:
            del st.query_params["t"]
    except Exception:
        pass


if "trades" not in st.session_state:
    try:
        _v = st.query_params.get("t", "")
    except Exception:
        _v = ""
    st.session_state["trades"] = dec_trades(_v) if _v else []


def add_trade(t):
    tr = st.session_state["trades"]
    if any(x["a"] == t["a"] and x.get("sd", "spot") == t.get("sd", "spot") for x in tr):
        st.toast("این معامله قبلاً ثبت شده ✅")
        return
    t["d"] = time.strftime("%Y-%m-%d")
    for k in ("e", "s", "t", "q", "lq"):
        if k in t:
            t[k] = float(f"{t[k]:.8g}")
    tr.append(t)
    save_trades()
    st.toast("در «معاملات من» ثبت شد ✅")


def live_price(sym):
    if sym == "طلا":
        df = ca.fetch_gold()
        return float(df.close.iloc[-1]) if df is not None and len(df) else None
    df = ca.nobitex_ohlcv(sym)
    if df is None:
        ex = ca.get_exchange()
        df = ca.fetch_ohlcv(ex, sym) if ex else None
    return float(df.close.iloc[-1]) if df is not None and len(df) else None


# ------------------------------ تحلیل ------------------------------
def run_analysis(n, custom, use_tv, use_news, gold_on, deep, bar, cq_key=""):
    ex = ca.get_exchange()
    mk = ca.fetch_markets()
    mk_by = {x["symbol"].upper(): x for x in (mk or [])}
    if custom:
        coins = [{"symbol": s.lower(), "name": s} for s in custom]
    elif mk:
        coins = mk[:n]
    else:
        coins, mk_by = ca.nobitex_coin_list(n)
    news = ca.load_news() if use_news else []
    fg_val, fg_txt = ca.fear_greed()
    macro = ca.macro_mood(news) if news else None
    onc = ca.cq_onchain(cq_key) if cq_key else {}
    llama = ca.llama_protocols() if deep else {}
    rows, ctx, total = [], {}, len(coins) + (1 if gold_on else 0)

    def build(sym, a, ns, nh, tv, fs, fn, cov, cx=None, ni=None):
        d = ca.decide(a, fs, ns, tv, fg_val, cx)
        sh = ca.decide_short(a, fs, ns, tv, fg_val, cx)
        return dict(asset=sym, price=a["price"], action=d["action"], score=d["total"], conf=d["conf"], note=d["note"],
                    entry=d["entry"], stop=d["stop"], target=d["target"], win=a["bt"]["win"], n=a["bt"]["n"],
                    reliable=a["bt"]["reliable"], tv=tv, dscore=a["d"], wscore=a["w"], info=a["info"], news=nh,
                    fscore=fs, fnotes=fn, fcov=cov, short=sh,
                    news_items=ni or [], onz=(cx or {}).get("onchain_z"),
                    atr=a["atr"], lv=a.get("lv", {}), soft=ca.relaxed_daily(a, fs, ns, tv, fg_val, cx))

    for i, c in enumerate(coins):
        sym = c["symbol"].upper()
        bar.progress(i / total, text=f"در حال تحلیل {sym} ({i + 1} از {total})")
        a = ca.analyze(ca.get_ohlcv(ex, sym))
        if a:
            row = mk_by.get(sym)
            ll = ca.match_llama(llama, row, sym)
            fs, fn, cov = ca.fund_analysis(row, ll, None)
            ns, nh = ca.news_score(news, c["name"], sym)
            tv = ca.tv_reco(sym) if use_tv else None
            cx = {"onchain_z": onc.get(sym)}
            ni = ca.news_hits(news, c["name"], sym)
            rows.append(build(sym, a, ns, nh, tv, fs, fn, cov, cx, ni))
            ctx[sym] = (a, ns, nh, tv, row, ll, cx, ni)
        time.sleep(ex.rateLimit / 1000 if ex else 0.3)

    if deep:   # فاندامنتال عمیق (فعالیت توسعه‌دهنده) فقط برای کاندیدها، به‌خاطر محدودیت نرخ
        cands = [r for r in rows if r["action"] == "BUY" or r["short"]["action"] == "SHORT"][:8]
        for j, r in enumerate(cands):
            bar.progress(len(coins) / total, text=f"فاندامنتال عمیق {r['asset']} ({j + 1} از {len(cands)})")
            a, ns, nh, tv, row, ll, cx, ni = ctx[r["asset"]]
            if row and row.get("id"):
                dev = ca.dev_data(row["id"])
                if dev:
                    fs, fn, cov = ca.fund_analysis(row, ll, dev)
                    r.update(build(r["asset"], a, ns, nh, tv, fs, fn, cov, cx, ni))
                    r["proj"] = dev
                time.sleep(4)

    if gold_on:
        bar.progress(len(coins) / total, text="در حال تحلیل طلا")
        a = ca.analyze(ca.fetch_gold())
        if a:
            tv = ca.tv_reco("XAUUSD", gold=True) if use_tv else None
            g = build("طلا", a, 0, 0, tv, 0.0, ["طلا فاندامنتال ارز دیجیتال ندارد"], 0)
            g["short"] = dict(action="HOLD", total=0, conf=0, note="تعهدی برای طلا پشتیبانی نمی‌شود",
                              entry=a["price"], stop=a["price"], target=a["price"])
            rows.append(g)
    bar.progress(1.0, text="تمام شد ✅")
    return dict(rows=rows, fg=(fg_val, fg_txt), at=time.strftime("%H:%M  %Y-%m-%d"), macro=macro)


def run_short(coins, tf, use_tv, fee, bar, cq_key=""):
    ex = ca.get_exchange()
    fg_val, _ = ca.fear_greed()
    onc = ca.cq_onchain(cq_key) if cq_key else {}
    blk = ca.event_block()
    rows = []
    for i, sym in enumerate(coins):
        bar.progress(i / len(coins), text=f"در حال تحلیل {sym} ({i + 1} از {len(coins)})")
        a = ca.analyze_tf(ca.get_ohlcv(ex, sym, tf), tf, fee)
        if a:
            tv = ca.tv_reco(sym, tf=tf) if use_tv else None
            cx = dict(event=blk, funding=ca.funding_rate(sym), onchain_z=onc.get(sym))
            rows.append(dict(asset=sym, a=a, tv=tv, sig=ca.decide_intraday(a, tv, fg_val, fee, cx),
                             soft=ca.relaxed_intraday(a, tv, fg_val, fee, cx)))
        time.sleep(ex.rateLimit / 1000 if ex else 0.3)
    bar.progress(1.0, text="تمام شد ✅")
    return dict(rows=rows, tf=tf, at=time.strftime("%H:%M  %Y-%m-%d"), fee=fee)


# ------------------------------ سربرگ ------------------------------
st.markdown('<div class="hero"><b>📊 دستیار تحلیل بازار</b>'
            '<span>بگو چقدر سرمایه داری؛ بهت می‌گم کی بخری، کجا حد ضرر بذاری و چقدر وارد بشی.</span>'
            '<div class="tags"><i>🛡 حد ضرر خودکار</i><i>✅ چند فیلتر تایید</i><i>⚡ اسپات و تعهدی</i><i>📒 پیگیری معاملات</i></div></div>',
            unsafe_allow_html=True)

# ------------------------------ تنظیمات ------------------------------
def cap_money(x):
    return fa(f"{x:,.0f}")


def _saved_usd():
    try:
        v = st.query_params.get("u", "")
        return float(v) if v else None
    except Exception:
        return None


if "usd_saved" not in st.session_state:
    st.session_state["usd_saved"] = _saved_usd()


def _on_usd():
    v = float(st.session_state["usd_manual"])
    st.session_state["usd_saved"] = v
    try:
        st.query_params["u"] = str(int(v))
    except Exception:
        pass


def remember_usd(v):
    st.session_state["usd_saved"] = float(v)
    try:
        st.query_params["u"] = str(int(v))
    except Exception:
        pass


max_share, risk_total, auto = 20, 3.0, True
count, custom_txt, use_tv, use_news, gold_on, deep, lev_cap, fee_pct = 30, "", True, True, True, True, 3, 0.5
cq_key, extra_margin = "", ""
try:
    cq_key = st.secrets.get("CRYPTOQUANT_KEY", "")
except Exception:
    cq_key = ""
with st.expander("⚙️ تنظیمات من", expanded="res" not in st.session_state):
    capital = st.number_input("💰 سرمایه‌ی شما (تومان)", min_value=1_000_000, value=50_000_000, step=5_000_000,
                              help="کل پولی که برای بازار کنار گذاشتی.")
    st.caption(f"= {cap_money(capital)} تومان")
    risk_pct = st.slider("🛑 ریسک هر معامله (٪ از سرمایه)", 0.25, 3.0, 1.0, 0.25,
                         help="اگه حد ضرر بخوره، حداکثر همین درصد از کل سرمایه‌ات از دست میره. ۱٪ رایج و محتاطانه است.")
    st.caption(f"یعنی اگر حد ضرر بخورد، حداکثر **{cap_money(capital * risk_pct / 100)} تومان** ({fa(f'{risk_pct:.2f}')}٪ سرمایه) از دست می‌دهی."
               + (" ⚠️ این عدد برای معامله‌گر تازه‌کار بالاست." if risk_pct > 2 else ""))
    st.number_input("💵 نرخ تتر/دلار امروز (تومان)", min_value=1000, value=int(st.session_state["usd_saved"] or 98000), step=500,
                    key="usd_manual", on_change=_on_usd,
                    help="اگر برنامه خودکار نتواند نرخ را بگیرد، همین عدد استفاده می‌شود و برای دفعه‌ی بعد روی گوشی تو ذخیره می‌ماند.")
    st.caption("نرخ ذخیره‌شده: " + (cap_money(st.session_state["usd_saved"]) + " تومان" if st.session_state["usd_saved"]
                                    else "هنوز وارد نکرده‌ای (اگر خودکار نشد، اینجا بزن)"))
    if st.checkbox("تنظیمات پیشرفته"):
        max_share = st.slider("سقف هر معامله (٪ از سرمایه)", 5, 50, 20, 5)
        st.caption(f"یعنی حداکثر **{cap_money(capital * max_share / 100)} تومان** روی هر ارز." +
                   (" ⚠️ تمرکز زیاد روی یک ارز." if max_share > 30 else ""))
        risk_total = st.slider("سقف ریسک کل همه‌ی معاملات (٪)", 1.0, 10.0, 3.0, 0.5)
        st.caption(f"یعنی اگر همه‌ی معاملات هم‌زمان حد ضرر بخورند، حداکثر **{cap_money(capital * risk_total / 100)} تومان** "
                   f"({fa(f'{risk_total:.1f}')}٪ سرمایه) از دست می‌دهی." + (" ⚠️ بالاتر از ۵٪ خطرناک است." if risk_total > 5 else ""))
        lev_cap = st.slider("حداکثر اهرم در تعهدی (×)", 1, 5, 3, 1,
                            help="اهرم واقعی پیشنهادی همیشه طوری است که لیکوئید خیلی دورتر از حد ضرر باشد و هرگز بیشتر از این سقف نمی‌شود.")
        st.caption(f"اهرم {fa(lev_cap)}× یعنی هر ۱٪ حرکت قیمت = {fa(lev_cap)}٪ سود یا زیان روی مارجین. "
                   "نوبیتکس طبق خبرهای منتشرشده تا ۵× (و برای چند ارز تا ۱۰×) می‌دهد؛ ابزار عمداً پایین‌تر پیشنهاد می‌دهد.")
        fee_pct = st.slider("کارمزد رفت‌وبرگشت در صرافی (٪) — برای کوتاه‌مدت", 0.1, 1.0, 0.5, 0.05,
                            help="مجموع کارمزد باز و بستن یک معامله. عدد واقعی صرافی‌ات را بگذار؛ سیگنال‌های کوتاه‌مدت بعد از کسر آن بررسی می‌شوند.")
        st.caption(f"یعنی از هر ۱۰ میلیون تومان معامله، **{cap_money(10_000_000 * fee_pct / 100)} تومان** فقط کارمزد باز و بستن است.")
        auto = st.checkbox("اول تلاش کن نرخ دلار را خودکار از صرافی‌های ایرانی بگیری", value=True)
        count = st.slider("تعداد ارز برای تحلیل", 10, 100, 30, 10, help="هرچه بیشتر، کندتر.")
        st.caption(f"{fa(count)} ارز؛ زمان تقریبی تحلیل: {fa(max(1, round(count * 3 / 60)))} تا {fa(max(2, round(count * 6 / 60)))} دقیقه.")
        custom_txt = st.text_input("یا ارزهای دلخواه (با فاصله)", placeholder="BTC ETH SOL")
        extra_margin = st.text_input("ارزهای تعهدی دیگر که در صرافی‌ات فعالند (با فاصله)", placeholder="مثلاً AVAX LINK",
                                     help="فقط ارزهایی که برای تعهدی تایید شده‌اند در تب «تعهدی» می‌آیند. اگر ارز دیگری را در صرافی دیدی، اینجا اضافه کن.")
        use_tv = st.checkbox("تایید دوم از TradingView", value=True)
        use_news = st.checkbox("بررسی اخبار و فضای کلان (فدرال رزرو)", value=True)
        deep = st.checkbox("فاندامنتال عمیق (TVL، توسعه‌دهنده، اطلاعات پروژه)", value=True)
        gold_on = st.checkbox("طلا هم تحلیل شود", value=True)
        cq_key = st.text_input("کلید API کوانت (CryptoQuant) — اختیاری", type="password", value=cq_key,
                               help="داده‌ی آنچین (جریان ورود و خروج صرافی‌ها) فقط برای BTC و ETH. نیاز به حساب CryptoQuant دارد.")


def get_usd():
    """نرخ خودکار از چند صرافی؛ اگر نشد، نرخ ذخیره‌شده‌ی خودت؛ اگر آن هم نبود None."""
    v, src = (ca.usd_rate_toman(None) if auto else (None, ""))
    if not v and st.session_state.get("usd_saved"):
        v, src = float(st.session_state["usd_saved"]), "دستی (ذخیره‌شده)"
    return v, src


go = st.button("🔍 شروع تحلیل", type="primary", use_container_width=True)
if go:
    bar = st.progress(0.0, text="شروع... (حدود ۱ تا ۴ دقیقه)")
    st.session_state["res"] = run_analysis(count, custom_txt.upper().split(), use_tv, use_news, gold_on, deep, bar, cq_key)
    st.session_state["usd"] = get_usd()
    seen = st.session_state.setdefault("seen", {})
    for _r in st.session_state["res"]["rows"]:
        if _r["action"] == "BUY":
            seen.setdefault(_r["asset"], {"t": st.session_state["res"]["at"]})
    bar.empty()

t_spot, t_strat, t_st, t_mar, t_tr, t_det, t_guide = st.tabs(["📊 اسپات", "🧭 استراتژی", "⏱ کوتاه‌مدت (اسپات)", "⚡ تعهدی", "📒 معاملات من", "🔎 جزئیات", "📖 راهنما"])
res = st.session_state.get("res")
usd, usd_src = st.session_state.get("usd", (None, ""))


def need_usd_box(prefix):
    st.markdown('<div class="note">💵 نرخ دلار خودکار گرفته نشد. برنامه برای تبدیل سرمایه‌ی تومانی تو به دلار و حساب کردن '
                'مبلغ ورود و حد ضرر، به این عدد نیاز دارد (دلیلش در تب «راهنما» توضیح داده شده). '
                'نرخ امروز تتر/دلار را وارد کن:</div>', unsafe_allow_html=True)
    v = st.number_input("نرخ دلار امروز (تومان)", min_value=1000, value=98000, step=500, key=f"usd_in_{prefix}")
    if st.button("✅ ثبت نرخ", key=f"usd_btn_{prefix}", use_container_width=True):
        remember_usd(v)
        st.session_state["usd"] = (float(v), "دستی (ذخیره‌شده)")
        st.rerun()


with t_spot:
    if not res:
        st.markdown(
            '<div class="card"><b>شروع سریع</b>'
            '<div class="step"><i>۱</i><span>در «تنظیمات من» سرمایه و ریسک مورد نظرت را وارد کن.</span></div>'
            '<div class="step"><i>۲</i><span>دکمه‌ی «شروع تحلیل» را بزن و چند دقیقه صبر کن.</span></div>'
            '<div class="step"><i>۳</i><span>اگر سیگنال خرید بود، بعد از خرید دکمه‌ی «خریدم» را بزن تا در «معاملات من» پیگیری شود.</span></div></div>',
            unsafe_allow_html=True)
    elif not res["rows"]:
        st.markdown('<div class="note">هیچ داده‌ای دریافت نشد. ممکن است صرافی‌ها از این سرور در دسترس نباشند. '
                    'چند دقیقه بعد دوباره امتحان کن یا ارزهای دلخواه (مثل BTC ETH) را در تنظیمات پیشرفته بده.</div>',
                    unsafe_allow_html=True)
    elif not usd:
        need_usd_box("spot")
    else:
        rows = res["rows"]
        cap_usd = capital / usd
        fg_val, fg_txt = res["fg"]
        buys = sorted([r for r in rows if r["action"] == "BUY"], key=lambda x: -x["conf"])
        sells = sorted([r for r in rows if r["action"] == "SELL"], key=lambda x: x["score"])
        holds = sorted([r for r in rows if r["action"] == "HOLD"], key=lambda x: -x["score"])

        for r in buys:
            r["qty"], r["value"], r["loss"] = ca.position(cap_usd, risk_pct, r["entry"], r["stop"], max_share / 100)
        tot = sum(r["loss"] for r in buys)
        scale = min(1.0, cap_usd * risk_total / 100 / tot) if tot else 1.0
        for r in buys:
            for k in ("qty", "value", "loss"):
                r[k] *= scale

        st.markdown(
            f'<div class="tiles"><div class="tile buy"><b>{fa(len(buys))}</b><small>🟢 خرید</small></div>'
            f'<div class="tile hold"><b>{fa(len(holds))}</b><small>⚪ صبر</small></div>'
            f'<div class="tile sell"><b>{fa(len(sells))}</b><small>🔴 فروش</small></div></div>', unsafe_allow_html=True)
        usd_txt = fa(f"{usd:,.0f}")
        chips = [f"💵 دلار: {usd_txt} تومان ({esc(usd_src)})", f"🕒 {fa(res['at'])}"]
        if fg_val is not None:
            chips.append(f"😨 ترس و طمع: {fa(fg_val)} ({FGFA.get(fg_txt, esc(fg_txt))})")
        st.markdown('<div class="chips">' + "".join(f"<span>{c}</span>" for c in chips) + "</div>", unsafe_allow_html=True)
        st.caption("سیگنال‌ها روی کندل‌های بسته‌شده‌ی روزانه حساب می‌شوند؛ پس در طول روز ثابت می‌مانند. قیمت و سطوح با قیمت لحظه‌ای است.")
        _ev = event_banner()
        if _ev:
            st.markdown(_ev, unsafe_allow_html=True)
        _mc = res.get("macro")
        if _mc:
            with st.expander(f"🏛 فضای کلان و فدرال رزرو: {_mc['label']}"):
                st.caption("تحلیل ساده‌ی کلیدواژه‌ای از تیترهای ۷۲ ساعت اخیر (نرخ بهره، تورم، تعرفه، اطلاعیه‌های فدرال رزرو)؛ معنی خبر را نمی‌فهمد.")
                st.markdown("".join(f'<div class="term"><span>• {esc(t)}</span></div>' for t in _mc["titles"]) or "تیتر مرتبطی پیدا نشد.",
                            unsafe_allow_html=True)

        if not buys:
            st.markdown('<div class="note">🕒 الان هیچ سیگنال خرید مطمئنی نیست. صبر کردن هم یک تصمیم درست است؛ '
                        'ابزار عمداً سخت‌گیر است و فقط وقتی همه‌ی فیلترها هم‌زمان تایید کنند «خرید» می‌دهد.</div>',
                        unsafe_allow_html=True)
        else:
            st.markdown("#### 🟢 سیگنال‌های خرید")
            for r in buys:
                st.markdown(buy_card(r, usd, cap_usd), unsafe_allow_html=True)
                if st.button(f"✅ خریدمش؛ ثبت در «معاملات من» ({r['asset']})", key=f"bought_{r['asset']}",
                             use_container_width=True):
                    add_trade(dict(a=r["asset"], sd="spot", e=r["entry"], s=r["stop"], t=r["target"], q=r["qty"]))
            st.markdown('<div class="tip">📌 برای ثبت سفارش قدم‌به‌قدم، تب «راهنما ← چطور سفارش بدهم؟» را بخوان. '
                        'حد ضرر را همان لحظه‌ی خرید ثبت کن.</div>', unsafe_allow_html=True)
            tot_pct = fa(f"{sum(r['loss'] for r in buys) / cap_usd * 100:.2f}")
            st.caption(f"مجموع ریسک همه‌ی خریدها: {tot_pct}٪ سرمایه (سقف تو: {fa(risk_total)}٪).")

        by = {r["asset"]: r for r in rows}
        now_buy = {r["asset"] for r in buys}
        gone = [(k, v) for k, v in st.session_state.get("seen", {}).items() if k not in now_buy]
        if gone:
            with st.expander(f"🕘 سیگنال‌های خرید قبلی که الان نیستند ({fa(len(gone))})"):
                st.caption("این ارزها قبلاً در همین نشست «خرید» بودند ولی تحلیل جدید دیگر تایید نکرد. اگر قبلاً خریدی، "
                           "در «معاملات من» ثبت کن تا با حد ضرر و هدف خودش پیگیری شود.")
                items = []
                for k, v in gone:
                    cur = by.get(k)
                    why_now = (LABEL[cur["action"]][0] + (" — " + cur["note"] if cur["note"] else "")) if cur else "در این تحلیل نبود"
                    items.append(f'<div class="rowl"><b>{esc(k)}</b><span>اولین بار: {fa(esc(v["t"]))}</span>'
                                 f'<small>الان: {esc(why_now)}</small></div>')
                st.markdown("".join(items), unsafe_allow_html=True)

        with st.expander(f"⚪ صبر ({fa(len(holds))})"):
            st.markdown("".join(list_row(r, usd) for r in holds) or "—", unsafe_allow_html=True)
        with st.expander(f"🔴 فروش / خروج ({fa(len(sells))})"):
            st.caption("اگه این ارزها را داری، شرایط تکنیکالشان ضعیف است؛ خروج یا کم کردن حجم را بررسی کن.")
            st.markdown("".join(list_row(r, usd) for r in sells) or "—", unsafe_allow_html=True)

STRAT_LIB = [
    ("📐 ۱) روندیابی با میانگین متحرک (Trend Following)",
     """**ایده:** تا وقتی قیمت بالای میانگین بلندمدت (مثلاً ۲۰۰ روزه) و روند صعودی است در بازار بمان؛ وقتی شکست، بیرون بیا. این روش در تحقیقات دانشگاهی روی دارایی‌های مختلف
(مثل مقاله‌ی «مومنتوم سری زمانی» و «تخصیص تاکتیکی» فِیبر) ثبت شده است.

**قوانین:** خرید وقتی قیمت بالای EMA ۲۰۰ و EMA ۵۰ بالای EMA ۲۰۰ است؛ خروج وقتی قیمت زیر EMA ۵۰ (محتاط‌تر: زیر EMA ۲۰۰) بسته شد؛ حد ضرر ۲ تا ۳ برابر ATR زیر ورود.

**نقطه‌ضعف:** در بازار بدون جهت (رنج) پشت‌سرهم ضرر کوچک می‌دهد. درصد برد معمولاً پایین (حدود ۳۵ تا ۴۵٪) و سودهای بزرگ کم‌تعدادند؛ باید تحمل داشت.
**در برنامه:** فیلتر «روند صعودی» در تب اسپات و کوتاه‌مدت، و آزمون این استراتژی در همین تب."""),
    ("🚀 ۲) شکست قله (Donchian / لاک‌پشت‌ها)",
     """**ایده:** وقتی قیمت از بالاترین قیمت ۵۵ روز اخیر عبور کرد، روند تازه‌ای شروع شده است. «لاک‌پشت‌ها» (ریچارد دنیس، دهه‌ی ۱۹۸۰) با همین نوع قواعد معروف شدند.

**قوانین:** ورود با شکست قله‌ی ۵۵ روزه؛ خروج وقتی قیمت زیر کف ۲۰ روزه بسته شد؛ حد ضرر ۲×ATR؛ اندازه‌ی پوزیشن طوری که ریسک هر معامله ۱ تا ۲٪ سرمایه باشد.

**نقطه‌ضعف:** شکست‌های کاذب زیاد است و سود بخشی از حرکت را از دست می‌دهی. **در برنامه:** فقط در آزمون استراتژی‌ها؛ سیگنال زنده‌اش را ندارد."""),
    ("🧲 ۳) مومنتوم و چرخش ارزها (Momentum / Dual Momentum)",
     """**ایده:** دارایی‌هایی که اخیراً قوی‌تر بوده‌اند، معمولاً کمی ادامه می‌دهند. نسخه‌ی «دوگانه»: اگر بازده ۹۰ روزه‌ی بازار مثبت نیست، در نقد (تتر) بمان.

**قوانین:** ماهی یک بار قوی‌ترین ارزهای لیست (از نظر بازده ۹۰ روزه، بالای میانگین ۲۰۰) را انتخاب کن؛ اگر بازده بیت‌کوین ۹۰ روزه منفی بود، همه را در نقد نگه دار.

**نقطه‌ضعف:** در برگشت‌های ناگهانی دیر واکنش می‌دهد؛ ارزهای کوچک مومنتومی نوسان و ریسک نقدشوندگی دارند. **در برنامه:** «مومنتوم ۹۰ روزه» در آزمون استراتژی‌ها."""),
    ("🩹 ۴) خرید اصلاح در روند صعودی (Pullback)",
     """**ایده:** در روند صعودی، افت‌های کوتاه فرصت ورود با ریسک کمترند. خرید ارز در حال ریزش بدون روند، چاقو گرفتن است.

**قوانین:** فقط وقتی قیمت بالای EMA ۲۰۰ است؛ ورود وقتی قیمت به EMA ۲۰ یا ۵۰ برگشته و RSI زیر ۴۰ تا ۵۰ است؛ حد ضرر زیر آخرین کف؛ هدف قله‌ی قبلی؛ نسبت سود به ضرر حداقل ۱٫۵.

**نقطه‌ضعف:** اگر روند واقعی نباشد، اصلاح تبدیل به ریزش می‌شود؛ پس حد ضرر الزامی است. **در برنامه:** ترکیب RSI، بولینگر و فیلتر روند در امتیاز تکنیکال."""),
    ("🪙 ۵) میانگین‌گیری زمانی (DCA) برای هسته‌ی بلندمدت",
     """**ایده:** سرمایه‌ی هسته را به قسط‌های مساوی تقسیم کن و در فواصل ثابت (مثلاً هفتگی) بخر. هدفش حذف تلاش برای «زمان‌بندی کامل بازار» است.

**نکته‌ی صادقانه:** در بازارهای سهام، خرید یک‌جا به‌طور میانگین حدود دو سوم مواقع از DCA بهتر بوده؛ ولی در ارزهای بسیار پرنوسان DCA ریسک ورود در بدترین نقطه و فشار روانی را کم می‌کند.

**قوانین:** ۶ تا ۱۲ قسط هفتگی؛ اگر ترس و طمع زیر ۲۵ بود، یک قسط اضافه (اگر سرمایه‌ی نقد دارید)؛ اگر بالای ۸۰ بود، آن هفته رد کن؛ هسته فقط BTC و ETH."""),
    ("⚖️ ۶) هسته و اقماری + بازتوازن (Core‑Satellite)",
     """**ایده:** بخش بزرگ‌تر سرمایه در دارایی‌های بزرگ و کم‌ریسک‌تر (BTC و ETH)، بخش کوچک‌تر در معاملات فعال. دوره‌ای تقسیم را به حالت اولیه برمی‌گردانی.

**قوانین:** هر ماه یا سه ماه تقسیم سرمایه را چک کن؛ اگر بخشی بیش از ۲۰٪ از سهم هدفش منحرف شد، از برنده‌ها بفروش و به بخش‌های عقب‌مانده بده؛ سود معاملات فعال را به هسته منتقل کن."""),
    ("📏 ۷) اندازه‌ی پوزیشن بر اساس ریسک و نوسان",
     """**ایده:** مهم‌تر از «چه بخری»، «چقدر بخری» است. مبلغ را طوری انتخاب کن که اگر حد ضرر خورد، فقط درصد ثابتی (۰٫۵ تا ۱٪) از کل سرمایه را از دست بدهی. وقتی نوسان بالاست (ATR بزرگ)، حجم کمتر می‌شود.

**قوانین:** ریسک هر معامله ≤ ۱٪؛ ریسک همه‌ی معاملات هم‌زمان ≤ ۳ تا ۵٪؛ بعد از ضرر، حجم را زیاد نکن (مارتینگل ممنوع). شرط‌بندی کسری کِلی (Kelly) فقط نسخه‌ی خیلی کوچک (مثلاً یک‌چهارم) و فقط برای کسی که آمار دقیق دارد.
**در برنامه:** همه‌ی مبلغ‌های ورود و اهرم‌ها بر همین پایه‌اند."""),
    ("🧭 ۸) فیلتر وضعیت بازار و رویدادها",
     """**ایده:** وقتی بیت‌کوین زیر روند بلندمدت است یا رویداد بزرگی در راه است (مثل تصمیم فدرال رزرو)، ریسک را کم کن.

**قوانین:** اگر روند BTC نزولی است، نصف سهم سوینگ و کوتاه‌مدت به نقد برود؛ ۳ ساعت قبل تا ۱٫۵ ساعت بعد از رویدادهای مهم معامله‌ی کوتاه‌مدت جدید باز نکن؛ فاندینگ خیلی بالا یعنی لانگ‌ها شلوغ‌اند.
**در برنامه:** تقسیم سرمایه‌ی همین تب و هشدار رویدادها."""),
    ("🚫 چه کارهایی نکنیم؟",
     """- **مارتینگل:** بعد از ضرر، حجم را دو برابر کردن؛ مسیر مطمئن نابودی سرمایه است.
- **اهرم بالا:** اهرم ۱۰× یعنی یک حرکت ۱۰٪ مخالف، کل مارجین را می‌برد.
- **معامله‌ی بدون حد ضرر** یا برداشتن حد ضرر وسط معامله.
- **جبران عصبی:** بعد از ضرر، فوراً معامله‌ی بزرگ‌تر.
- **دنبال کردن سیگنال کانال‌های ناشناس** و پامپ‌ها.
- **همه‌ی سرمایه روی یک ارز** یا یک معامله.
- **معامله‌ی زیاد:** کارمزد و نوسان تصادفی بیشتر سودها را می‌خورند."""),
]

with t_strat:
    st.markdown('<div class="note">🧭 «بهترین استراتژی دنیا» که همیشه سود بدهد وجود ندارد. این بخش چند روش معتبر (روندیابی، مومنتوم، DCA، هسته و اقماری، '
                'مدیریت ریسک) را بر اساس <b>سرمایه، ریسک‌پذیری، تجربه و وضعیت بازار</b> تو ترکیب می‌کند و می‌گوید چه کنی. '
                'این یک چارچوب عمومی است، نه توصیه‌ی مالی شخصی و نه تضمین سود.</div>', unsafe_allow_html=True)
    sg_goal = st.radio("هدف و افق زمانی", ["بلندمدت (ماه‌ها تا سال‌ها)", "ترکیبی", "سوینگ (روزها تا هفته‌ها)"], key="sg_goal")
    sg_risk = st.radio("تحمل ریسک", ["محتاط", "متعادل", "جسور"], key="sg_risk", horizontal=True, index=1)
    sg_exp = st.radio("تجربه‌ی معامله", ["مبتدی", "متوسط", "حرفه‌ای"], key="sg_exp", horizontal=True)
    st.caption(f"سرمایه: {cap_money(capital)} تومان (از «تنظیمات من»). مبتدی‌ها تعهدی و کوتاه‌مدت نمی‌گیرند.")

    # وضعیت بازار از BTC
    btc = next((r for r in res["rows"] if r["asset"] == "BTC"), None) if res else None
    regime = None
    if btc:
        tr_ = btc["info"]["trend"]
        regime = "bull" if (tr_ == "صعودی" and btc["wscore"] > 0) else ("bear" if tr_ == "نزولی" else "neutral")
        label = {"bull": "🟢 صعودی", "neutral": "⚪ خنثی / نامشخص", "bear": "🔴 نزولی"}[regime]
        fgv = res["fg"][0]
        reasons = [f"روند BTC: {tr_}", f"امتیاز هفتگی: {fa(round(btc['wscore']))}", f"RSI: {fa(round(btc['info']['rsi']))}"]
        if fgv is not None:
            reasons.append(f"ترس و طمع: {fa(fgv)}")
        if res.get("macro"):
            reasons.append("فضای کلان: " + res["macro"]["label"])
        st.markdown(f'<div class="card"><div class="top"><span class="name">وضعیت بازار: {label}</span></div>'
                    f'<div class="why">{" · ".join(esc(x) for x in reasons)}</div></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="tip">برای دیدن وضعیت بازار، اول «شروع تحلیل» را بزن (BTC باید در لیست باشد). '
                    'تا آن موقع بازار «خنثی» فرض می‌شود.</div>', unsafe_allow_html=True)
    plan = plan_alloc(sg_risk, sg_goal, sg_exp, regime or "neutral")
    _ev = event_banner()
    if _ev:
        st.markdown(_ev, unsafe_allow_html=True)

    st.markdown("#### ۱) سرمایه‌ات را این‌طور تقسیم کن")
    st.markdown(alloc_html(plan, capital), unsafe_allow_html=True)
    if regime == "bear":
        st.caption("چون روند بازار نزولی است، نصف سهم سوینگ و کوتاه‌مدت به نقد منتقل شد.")
    elif regime in (None, "neutral"):
        st.caption("چون وضعیت بازار خنثی/نامشخص است، ۲۰٪ از سهم سوینگ و کوتاه‌مدت به نقد منتقل شد.")

    amt = {k: capital * plan[k] / 100 for k in plan}
    n_dca = {"محتاط": 12, "متعادل": 8, "جسور": 6}[sg_risk]
    btc_share = 0.7 if sg_risk == "محتاط" else 0.65
    st.markdown("#### ۲) الان چه کنم؟")
    steps = []
    steps.append(f'<div class="step"><i>۱</i><span><b>ذخیره‌ی نقد ({fa(plan["cash"])}٪ = {num(amt["cash"])} تومان):</b> '
                 'به شکل تتر یا طلا نگه‌دار تا با تورم تومان ارزشش نیفتد. تتر و طلا هم ریسک خودشان را دارند (نوسان، توقف صرافی)؛ این پول معامله نمی‌شود، '
                 'فقط برای فرصت‌های واقعی و اضطرار است.</span></div>')
    if plan["core"]:
        per = amt["core"] / n_dca
        steps.append(f'<div class="step"><i>۲</i><span><b>هسته‌ی بلندمدت ({fa(plan["core"])}٪ = {num(amt["core"])} تومان):</b> '
                     f'به {fa(n_dca)} قسط هفتگی تقسیم کن؛ هر هفته {num(per)} تومان: {fa(round(btc_share * 100))}٪ بیت‌کوین و '
                     f'{fa(round((1 - btc_share) * 100))}٪ اتریوم. اگر ترس و طمع زیر ۲۵ بود یک قسط اضافه بخر و اگر بالای ۸۰ بود آن هفته رد کن. '
                     'هر ۳ ماه تقسیم سرمایه را بازتوازن کن.</span></div>')
    if plan["swing"]:
        maxpos = max(1, int(risk_total // risk_pct))
        steps.append(f'<div class="step"><i>۳</i><span><b>سوینگ ({fa(plan["swing"])}٪ = {num(amt["swing"])} تومان):</b> فقط از سیگنال‌های «خرید» '
                     f'تب اسپات، حداکثر {fa(maxpos)} معامله‌ی هم‌زمان، هر معامله با حد ضرر؛ ریسک هر معامله {num(capital * risk_pct / 100)} تومان. '
                     'اگر سیگنال نبود، این پول در نقد می‌ماند؛ معامله‌ی اجباری نکن.</span></div>')
    if plan["short"]:
        steps.append(f'<div class="step"><i>۴</i><span><b>کوتاه‌مدت و تعهدی ({fa(plan["short"])}٪ = {num(amt["short"])} تومان):</b> '
                     f'فقط وقتی تب «کوتاه‌مدت» یا «تعهدی» سیگنال داد؛ حداکثر ۳ معامله در روز؛ ریسک هر معامله ≤ {num(capital * 0.005)} تومان (۰٫۵٪)؛ '
                     f'اگر در یک روز {num(capital * 0.03)} تومان (۳٪) ضرر کردی، همان روز تمام. نزدیک رویدادهای فدرال معامله نکن.</span></div>')
    else:
        steps.append('<div class="step"><i>۴</i><span><b>کوتاه‌مدت و تعهدی:</b> با این پروفایل پیشنهاد نمی‌شود؛ تا تجربه و آمار معاملات خودت جمع نشده، سراغش نرو.</span></div>')
    st.markdown('<div class="card">' + "".join(steps) + "</div>", unsafe_allow_html=True)

    if res and usd and (plan["core"] or plan["swing"]):
        st.markdown("#### ۳) برنامه‌ی معامله: کدام ارز، در چه قیمتی، با چه مبلغی")
        if plan["core"]:
            dca_rows = []
            for sym_, sh_ in (("BTC", btc_share), ("ETH", 1 - btc_share)):
                rr_ = next((x for x in res["rows"] if x["asset"] == sym_), None)
                if rr_:
                    aw_ = amt["core"] / n_dca * sh_
                    dca_rows.append(f'<div class="rowl"><b>{sym_}</b><span>هر هفته {num(aw_)} تومان</span>'
                                    f'<span>≈ {qnum(aw_ / usd / rr_["price"])} واحد</span>'
                                    f'<small>قیمت فعلی: {num(rr_["price"] * usd)} تومان · {fa(n_dca)} هفته</small></div>')
            if dca_rows:
                st.markdown('<div class="card"><b>🪙 هسته‌ی بلندمدت (DCA)</b>' + "".join(dca_rows) + "</div>", unsafe_allow_html=True)
        if plan["swing"]:
            cap_usd_ = capital / usd
            maxpos_ = max(1, int(risk_total // risk_pct))
            sp_ = make_strategy_plans(res["rows"], cap_usd_, risk_pct, max_share / 100, amt["swing"] / usd, maxpos_, ca.position)
            names_ = {"روندیابی": "trend", "شکست قله": "breakout", "خرید اصلاح": "pullback", "مومنتوم": "momentum"}
            desc_ = {"trend": "ارزهایی که الان در روند صعودی کامل‌اند (EMA ۲۰ > ۵۰ > ۲۰۰ و قیمت بالای EMA ۵۰).",
                     "breakout": "ارزهایی که نزدیک یا بالای قله‌ی ۵۵ روزه‌اند؛ با شکست قله وارد می‌شوی.",
                     "pullback": "ارزهای روند صعودی که به میانگین برگشته‌اند و RSI پایین است؛ خرید روی اصلاح.",
                     "momentum": "قوی‌ترین ارزهای ۹۰ روز اخیر که بالای EMA ۲۰۰ هستند؛ ماهی یک بار بازبینی."}
            pick_ = st.radio("استراتژی سوینگ", list(names_), horizontal=True, key="sg_pick")
            k_ = names_[pick_]
            st.caption(desc_[k_] + f" (حداکثر {fa(maxpos_)} معامله‌ی هم‌زمان؛ ریسک هر معامله {cap_money(capital * risk_pct / 100)} تومان؛ سقف بخش سوینگ {cap_money(amt['swing'])} تومان)")
            if sp_[k_]:
                st.markdown(plan_html(sp_[k_], usd, k_), unsafe_allow_html=True)
                st.caption("«سفارش شرطی» یعنی هنوز نخر؛ سفارش را در صرافی روی همان قیمت بگذار. حد ضرر را بعد از خرید همان لحظه ثبت کن.")
            else:
                st.markdown('<div class="tip">الان هیچ ارزی شرایط این استراتژی را ندارد؛ پول این بخش در نقد می‌ماند. استراتژی دیگری را امتحان کن.</div>',
                            unsafe_allow_html=True)
    elif not res:
        st.markdown('<div class="tip">برای دیدن ارزها و قیمت‌های هر استراتژی، اول «شروع تحلیل» را بزن.</div>', unsafe_allow_html=True)

    st.markdown("#### ۴) آزمون استراتژی‌ها روی داده‌ی واقعی")
    st.caption("بازده و بیشترین افت چند استراتژی کلاسیک روی کندل‌های روزانه‌ی BTC و ETH (حدود ۲٫۷ سال اخیر، با کارمزد). "
               "این فقط یک دوره‌ی کوتاه و یک رژیم بازار است؛ گذشته آینده را تضمین نمی‌کند.")
    if st.button("🧪 آزمون استراتژی‌ها (BTC و ETH)", key="sg_bt", use_container_width=True):
        _ex = ca.get_exchange()
        with st.spinner("در حال گرفتن داده و آزمون..."):
            st.session_state["sg_bt_res"] = {
                sym: ca.strategy_backtest(ca.get_ohlcv(_ex, sym, "1d"), fee_pct / 200) for sym in ("BTC", "ETH")}
    if st.session_state.get("sg_bt_res"):
        for sym, rr in st.session_state["sg_bt_res"].items():
            st.markdown(strat_table(rr, f"{sym} — روزانه"), unsafe_allow_html=True)
        st.markdown('<div class="tip">«بیشترین افت» یعنی بدترین کاهش سرمایه از یک قله تا کف بعدی؛ برای زنده ماندن در بازار از بازده مهم‌تر است. '
                    'استراتژی‌ای که بازده بیشتر ولی افت بسیار عمیق دارد، روی کاغذ خوب و در عمل تحمل‌ناپذیر است.</div>', unsafe_allow_html=True)

    st.markdown("#### ۵) کتابخانه‌ی استراتژی‌ها")
    for title, body in STRAT_LIB:
        with st.expander(title):
            st.markdown(body)


def _allowed():
    return ca.MARGIN_COINS | set(extra_margin.upper().split())


def _scale_plans(plans, cap_usd):
    tot = sum(p[3]["loss"] for p in plans)
    sc = min(1.0, cap_usd * risk_total / 100 / tot) if tot else 1.0
    for _, _, _, pl in plans:
        for k in ("notional", "margin", "qty", "loss", "value"):
            if k in pl:
                pl[k] *= sc


def _plan_for(margin_mode, cap_usd, risk, entry, stop, side):
    if margin_mode:
        return ca.margin_plan(cap_usd, risk, entry, stop, side, lev_cap, max_share / 100)
    q, v, l = ca.position(cap_usd, risk, entry, stop, max_share / 100)
    return dict(qty=q, value=v, loss=l)


def short_ui(prefix, margin_mode):
    """تحلیل ساعتی و ۴ ساعته. margin_mode=False: اسپات (فقط خرید)؛ True: تعهدی (لانگ و شورت)."""
    tfc = st.radio("بازه‌ی معامله", ["۱ ساعته (چند ساعت)", "۴ ساعته (حدود یک روز)"], horizontal=True, key=f"{prefix}_tf")
    tfk = "1h" if tfc.startswith("۱") else "4h"
    n_st = st.slider("تعداد ارز", 5, 30, 12, 1, key=f"{prefix}_n", help="هرچه بیشتر، کندتر.")
    if st.button("⏱ تحلیل کوتاه‌مدت", key=f"{prefix}_go", use_container_width=True):
        base = [r["asset"] for r in res["rows"] if r["asset"] != "طلا"] if res else []
        if not base:
            base = [c["symbol"].upper() for c in ca.nobitex_coin_list(n_st)[0]]
        if margin_mode:
            al0 = _allowed()
            base = [x for x in base if x in al0] + [x for x in sorted(al0) if x not in base]
        bar2 = st.progress(0.0, text="شروع...")
        st.session_state[f"{prefix}_res"] = run_short(base[:n_st], tfk, use_tv, fee_pct / 100, bar2, cq_key)
        if not (st.session_state.get("usd") or (None,))[0]:
            st.session_state["usd"] = get_usd()
        bar2.empty()
    sres = st.session_state.get(f"{prefix}_res")
    if not sres:
        return
    usd_ = (st.session_state.get("usd") or (None, ""))[0]
    if not usd_:
        need_usd_box(prefix)
        return
    if not sres["rows"]:
        st.markdown('<div class="note">داده‌ی ساعتی دریافت نشد. چند دقیقه بعد دوباره امتحان کن.</div>', unsafe_allow_html=True)
        return
    cap_usd = capital / usd_
    al = _allowed()
    rows_ = [x for x in sres["rows"] if (not margin_mode) or x["asset"] in al]
    sides = ("long", "short") if margin_mode else ("long",)
    strict, soft = [], []
    for x in rows_:
        for side in sides:
            d = x["sig"][side]
            if d["action"] != "HOLD":
                strict.append((x, side, d))
            elif (x.get("soft") or {}).get(side):
                soft.append((x, side, x["soft"][side]))
    strict.sort(key=lambda z: -z[2]["conf"])
    soft.sort(key=lambda z: -z[2]["conf"])
    plans = [(x, s_, d, _plan_for(margin_mode, cap_usd, risk_pct, d["entry"], d["stop"], s_)) for x, s_, d in strict]
    plans = [p for p in plans if p[3]]
    _scale_plans(plans, cap_usd)
    soft_plans = [(x, s_, d, _plan_for(margin_mode, cap_usd, risk_pct / 2, d["entry"], d["stop"], s_)) for x, s_, d in soft]
    soft_plans = [p for p in soft_plans if p[3]]
    nl = sum(1 for p in plans if p[1] == "long")
    ns_ = sum(1 for p in plans if p[1] == "short")
    tiles = f'<div class="tile buy"><b>{fa(nl)}</b><small>📈 {"لانگ" if margin_mode else "خرید"}</small></div>'
    if margin_mode:
        tiles += f'<div class="tile sell"><b>{fa(ns_)}</b><small>📉 شورت</small></div>'
    tiles += f'<div class="tile hold"><b>{fa(len(soft_plans))}</b><small>💡 فرصت احتمالی</small></div>'
    st.markdown(f'<div class="tiles">{tiles}</div>', unsafe_allow_html=True)
    fee_txt = fa(f"{sres['fee'] * 100:.2f}")
    st.markdown(f'<div class="chips"><span>🕒 {fa(sres["at"])}</span><span>⏱ بازه: {"۱ ساعته" if sres["tf"] == "1h" else "۴ ساعته"}</span>'
                f'<span>💸 کارمزد رفت‌وبرگشت: {fee_txt}٪</span></div>', unsafe_allow_html=True)
    if not plans:
        st.markdown('<div class="note">🕒 الان هیچ سیگنال مطمئنی نیست. فرصت‌های احتمالی (تایید ناقص) و وضعیت همه‌ی ارزها را پایین ببین؛ '
                    'معامله‌ی اجباری نکن.</div>', unsafe_allow_html=True)

    def render(x, side, d, pl, key_prefix, soft_mode=False):
        a = x["a"]
        btx = a["bts"] if side == "short" else a["bt"]
        rw = dict(asset=x["asset"], info=a["info"], n=btx["n"], win=btx["win"], tv=x["tv"])
        if soft_mode:
            st.markdown(soft_note(d.get("warns", [])), unsafe_allow_html=True)
        if margin_mode:
            st.markdown(margin_card(rw, side, d, pl, usd_, cap_usd), unsafe_allow_html=True)
            tr = dict(a=x["asset"], sd=side, e=d["entry"], s=d["stop"], t=d["target"], q=pl["qty"], lv=pl["lev"], lq=pl["liq"])
        else:
            r2 = dict(rw, price=a["price"], entry=d["entry"], stop=d["stop"], target=d["target"], conf=d["conf"],
                      qty=pl["qty"], value=pl["value"], loss=pl["loss"])
            st.markdown(buy_card(r2, usd_, cap_usd), unsafe_allow_html=True)
            tr = dict(a=x["asset"], sd="spot", e=d["entry"], s=d["stop"], t=d["target"], q=pl["qty"])
        net_txt = fa(f"{d['net'] * 100:.2f}")
        st.caption(f"اگر به هدف برسد، سود خالص تقریبی بعد از کارمزد: {net_txt}٪ از قیمت ورود"
                   + (" (قبل از اثر اهرم)." if margin_mode else "."))
        if st.button(f"✅ معامله را باز کردم؛ ثبت ({x['asset']})", key=f"{key_prefix}_{side}_{x['asset']}", use_container_width=True):
            add_trade(tr)

    for x, side, d, pl in plans:
        render(x, side, d, pl, f"{prefix}_k")
    if soft_plans:
        with st.expander(f"💡 فرصت‌های احتمالی با تایید ناقص ({fa(len(soft_plans))})"):
            st.caption("جهت و شرایط اصلی برقرار است ولی بعضی تاییدهای ثانویه (بک‌تست، TradingView، ...) ناقص‌اند. ریسک این‌ها بیشتر است؛ حجمشان نصف شده.")
            for x, side, d, pl in soft_plans:
                render(x, side, d, pl, f"{prefix}_s", True)
    with st.expander("🗺 وضعیت همه‌ی ارزها (جهت و دلیل نبودن سیگنال)"):
        mp = []
        for x in sorted(rows_, key=lambda z: -z["a"]["tech"]):
            lg, sg_ = x["sig"]["long"], x["sig"]["short"]
            lt = "✅ سیگنال" if lg["action"] != "HOLD" else (lg["note"] or "امتیاز به آستانه نرسیده")
            stx = "✅ سیگنال" if sg_["action"] != "HOLD" else (sg_["note"] or "امتیاز به آستانه نرسیده")
            mp.append(map_row(x["asset"], x["a"]["tech"], lt, stx if margin_mode else "—"))
        st.markdown("".join(mp), unsafe_allow_html=True)
    if plans or soft_plans:
        st.markdown('<div class="tip">⏰ سیگنال ساعتی بعد از چند ساعت کهنه می‌شود؛ اگر تا آخر همان روز به هدف یا حد ضرر نرسید، ببند. '
                    'برای تعهدی نوبیتکس طبق اطلاعات منتشرشده، موقعیت تا پایان همان روز معتبر است و بعدش خودکار تمدید می‌شود '
                    '(با کارمزد و سهم استخر از سود)؛ پس کوتاه‌مدت را قبل از ساعت ۲۴ ببند. '
                    'قانون روزانه: حداکثر ۳ معامله و اگر ۳٪ سرمایه ضرر کردی، آن روز دیگر معامله نکن.</div>', unsafe_allow_html=True)


def daily_margin_ui():
    if not res:
        st.info("اول «شروع تحلیل» را بزن.")
        return
    if not res["rows"]:
        st.info("داده‌ای دریافت نشد.")
        return
    usd_ = (st.session_state.get("usd") or (None, ""))[0]
    if not usd_:
        need_usd_box("mar")
        return
    rows = res["rows"]
    cap_usd = capital / usd_
    allowed = _allowed()
    st.caption("فقط ارزهای تعهدی تاییدشده (طبق خبرهای منتشرشده): " + "، ".join(sorted(allowed)))
    longs_all = sorted([r for r in rows if r["action"] == "BUY" and r["asset"] != "طلا"], key=lambda x: -x["conf"])
    shorts_all = sorted([r for r in rows if r["short"]["action"] == "SHORT"], key=lambda x: -x["short"]["conf"])
    longs = [r for r in longs_all if r["asset"] in allowed]
    shorts = [r for r in shorts_all if r["asset"] in allowed]
    out_l = [r["asset"] for r in longs_all if r["asset"] not in allowed]
    out_s = [r["asset"] for r in shorts_all if r["asset"] not in allowed]
    plans = []
    for r in longs:
        pl = ca.margin_plan(cap_usd, risk_pct, r["entry"], r["stop"], "long", lev_cap, max_share / 100)
        if pl:
            plans.append((r, "long", r, pl))
    for r in shorts:
        sg = r["short"]
        pl = ca.margin_plan(cap_usd, risk_pct, sg["entry"], sg["stop"], "short", lev_cap, max_share / 100)
        if pl:
            plans.append((r, "short", sg, pl))
    _scale_plans(plans, cap_usd)
    soft_plans = []
    for r in rows:
        if r["asset"] not in allowed or r["asset"] == "طلا":
            continue
        for side, sg in (r.get("soft") or {}).items():
            if (side == "long" and r["action"] == "BUY") or (side == "short" and r["short"]["action"] == "SHORT"):
                continue
            pl = ca.margin_plan(cap_usd, risk_pct / 2, sg["entry"], sg["stop"], side, lev_cap, max_share / 100)
            if pl:
                soft_plans.append((r, side, sg, pl))
    soft_plans.sort(key=lambda z: -z[2]["conf"])
    st.markdown(
        f'<div class="tiles"><div class="tile buy"><b>{fa(len(longs))}</b><small>📈 لانگ</small></div>'
        f'<div class="tile sell"><b>{fa(len(shorts))}</b><small>📉 شورت</small></div>'
        f'<div class="tile hold"><b>{fa(len(soft_plans))}</b><small>💡 فرصت احتمالی</small></div></div>', unsafe_allow_html=True)
    if not plans:
        st.markdown('<div class="note">🕒 الان هیچ سیگنال تعهدی مطمئنی نیست. فرصت‌های احتمالی و «نقشه‌ی ارزها» را پایین ببین؛ '
                    'شورت از لانگ هم سخت‌گیرانه‌تر است.</div>', unsafe_allow_html=True)
    for r, side, sg, pl in plans:
        st.markdown(margin_card(r, side, sg, pl, usd_, cap_usd), unsafe_allow_html=True)
        if st.button(f"✅ پوزیشن را باز کردم؛ ثبت در «معاملات من» ({r['asset']} {'لانگ' if side == 'long' else 'شورت'})",
                     key=f"m_{side}_{r['asset']}", use_container_width=True):
            add_trade(dict(a=r["asset"], sd=side, e=sg["entry"], s=sg["stop"], t=sg["target"], q=pl["qty"], lv=pl["lev"], lq=pl["liq"]))
    if soft_plans:
        with st.expander(f"💡 فرصت‌های احتمالی با تایید ناقص ({fa(len(soft_plans))})"):
            st.caption("جهت، فاندامنتال و هم‌جهتی روزانه/هفتگی برقرار است ولی بعضی تاییدهای ثانویه ناقص‌اند. ریسک بیشتر؛ حجم نصف شده.")
            for r, side, sg, pl in soft_plans:
                st.markdown(soft_note(sg.get("warns", [])), unsafe_allow_html=True)
                st.markdown(margin_card(r, side, sg, pl, usd_, cap_usd), unsafe_allow_html=True)
                if st.button(f"✅ ثبت ({r['asset']} {'لانگ' if side == 'long' else 'شورت'})", key=f"ms_{side}_{r['asset']}",
                             use_container_width=True):
                    add_trade(dict(a=r["asset"], sd=side, e=sg["entry"], s=sg["stop"], t=sg["target"], q=pl["qty"], lv=pl["lev"], lq=pl["liq"]))
    with st.expander("🗺 نقشه‌ی ارزهای تعهدی: بالا می‌رود یا پایین؟"):
        st.caption("جهت هر ارز، دلیل نبودن سیگنال، و سطح‌هایی که اگر شکسته شوند احتمال سیگنال بیشتر می‌شود (کندل روزانه).")
        mp = []
        for r in sorted([x for x in rows if x["asset"] in allowed and x["asset"] != "طلا"],
                        key=lambda z: -(0.6 * z["dscore"] + 0.4 * z["wscore"])):
            tech_ = 0.6 * r["dscore"] + 0.4 * r["wscore"]
            lt = "✅ سیگنال" if r["action"] == "BUY" else (r["note"] or "امتیاز به آستانه نرسیده")
            stx = "✅ سیگنال" if r["short"]["action"] == "SHORT" else (r["short"]["note"] or "امتیاز به آستانه نرسیده")
            lvl = r.get("lv") or {}
            trig = (f'لانگ: اگر بالای {num(lvl["hi20"] * usd_)} بسته شد · شورت: اگر زیر {num(lvl["lo20"] * usd_)} بسته شد' if lvl else "")
            mp.append(map_row(r["asset"], tech_, lt, stx, trig))
        st.markdown("".join(mp) or "—", unsafe_allow_html=True)
    if plans or soft_plans:
        st.caption("قیمت لیکوئید و مارجین تقریبی‌اند؛ عدد دقیق (به‌همراه هزینه‌ی نگهداری پوزیشن) را در صرافی خودت ببین. "
                   "حد ضرر را همان لحظه ثبت کن و پوزیشن را بی‌حد ضرر رها نکن.")
    if out_l or out_s:
        with st.expander(f"🚫 سیگنال‌های خارج از ارزهای تعهدی تاییدشده ({fa(len(out_l) + len(out_s))})"):
            st.caption("این ارزها سیگنال دارند ولی در فهرست تعهدی تاییدشده نیستند؛ شاید در صرافی تعهدی نداشته باشند. اگر داشتند، در تنظیمات پیشرفته اضافه‌شان کن.")
            st.markdown("".join(f'<div class="rowl"><b>{esc(x)}</b><span>لانگ</span></div>' for x in out_l) +
                        "".join(f'<div class="rowl"><b>{esc(x)}</b><span>شورت</span></div>' for x in out_s), unsafe_allow_html=True)


with t_st:
    st.markdown('<div class="note">⏱ <b>اسپات کوتاه‌مدت</b> (فقط خرید و فروش معمولی، بدون اهرم). معامله‌ی ساعتی و روزانه سخت‌ترین نوع معامله است: '
                'کارمزد و نوسان‌های تصادفی سهم بزرگی از سود را می‌خورند و بیشتر معامله‌گران خرد در آن ضرر می‌کنند. این بخش فقط سیگنال‌هایی می‌دهد '
                'که در گذشته <b>بعد از کارمزد</b> هم جواب داده‌اند. برای لانگ و شورت با اهرم، تب «⚡ تعهدی» را باز کن.</div>', unsafe_allow_html=True)
    _ev = event_banner()
    if _ev:
        st.markdown(_ev, unsafe_allow_html=True)
    short_ui("sp", False)

with t_mar:
    st.markdown('<div class="note">⚠️ معامله‌ی تعهدی (اهرمی) ریسک بسیار بیشتری از اسپات دارد: با اهرم، ضرر هم چند برابر می‌شود '
                'و اگر قیمت به «قیمت لیکوئید» برسد، کل مارجین از دست می‌رود. اهرم پیشنهادی این ابزار عمداً پایین است و '
                'حد ضرر خیلی زودتر از لیکوئید فعال می‌شود. اگر با تعهدی آشنا نیستی، اول تب «راهنما» را بخوان.</div>', unsafe_allow_html=True)
    hz = st.radio("افق معامله", ["چنددروزه (کندل روزانه)", "ساعتی تا یک‌روزه (کندل ۱ و ۴ ساعته)"], key="mg_hz")
    st.caption("چنددروزه: پوزیشن چند روز می‌ماند و هزینه‌ی تمدید روزانه دارد. ساعتی: همان روز ببند. هر دو «لانگ» (اگر بالا می‌رود) و «شورت» (اگر پایین می‌آید) می‌دهند.")
    _ev = event_banner()
    if _ev:
        st.markdown(_ev, unsafe_allow_html=True)
    if hz.startswith("ساعتی"):
        short_ui("mg", True)
    else:
        daily_margin_ui()

with t_tr:
    trades = st.session_state["trades"]
    if trades and not usd:
        usd, usd_src = get_usd()
        st.session_state["usd"] = (usd, usd_src)
    if not trades:
        st.markdown('<div class="tip">📒 هنوز معامله‌ای ثبت نکردی. بعد از اینکه یک سیگنال را در صرافی خریدی (یا پوزیشن تعهدی باز کردی)، '
                    'دکمه‌ی «ثبت در معاملات من» را بزن. اینجا با حد ضرر و هدف خودش پیگیری می‌شود، حتی اگر تحلیل بعدی دیگر آن ارز را '
                    'پیشنهاد نکند.</div>', unsafe_allow_html=True)
    else:
        if st.button("🔄 به‌روزرسانی قیمت‌ها", key="refresh_px", use_container_width=True):
            px = st.session_state.setdefault("px", {})
            with st.spinner("در حال گرفتن قیمت‌ها..."):
                for t in trades:
                    p = live_price(t["a"])
                    if p:
                        px[t["a"]] = p
            st.session_state["px_at"] = time.strftime("%H:%M")
        if st.session_state.get("px_at"):
            st.caption(f"آخرین به‌روزرسانی قیمت: {fa(st.session_state['px_at'])}")
        px = st.session_state.get("px", {})
        by = {r["asset"]: r for r in (res["rows"] if res else [])}
        for i, t in enumerate(list(trades)):
            cur = px.get(t["a"]) or (by[t["a"]]["price"] if t["a"] in by else None)
            sig = by[t["a"]]["action"] if t["a"] in by else None
            st.markdown(trade_card(t, cur, usd, sig), unsafe_allow_html=True)
            if st.button("🗑 معامله بسته شد؛ حذف از لیست", key=f"del_{i}_{t['a']}_{t.get('sd', 'spot')}",
                         use_container_width=True):
                trades.pop(i)
                save_trades()
                st.rerun()
    with st.expander("💾 پشتیبان‌گیری و بازیابی"):
        st.caption("معاملات در «لینک برنامه» روی همین گوشی ذخیره می‌شوند؛ پس همیشه از همان لینک (یا آیکن صفحه‌ی اصلی) وارد شو. "
                   "برای اطمینان، گاهی فایل پشتیبان بگیر.")
        st.download_button("⬇️ ذخیره‌ی معاملات در فایل", data=json.dumps(trades, ensure_ascii=False),
                           file_name="my_trades.json", mime="application/json", use_container_width=True)
        up = st.file_uploader("⬆️ بازیابی از فایل پشتیبان", type="json", key="trades_up")
        if up is not None and st.button("بازیابی معاملات", key="restore_btn", use_container_width=True):
            try:
                data = json.loads(up.read().decode("utf-8"))
                if isinstance(data, list):
                    st.session_state["trades"] = [x for x in data if isinstance(x, dict) and "a" in x and "e" in x]
                    save_trades()
                    st.rerun()
            except Exception:
                st.error("فایل معتبر نبود.")

with t_det:
    if not res or not res["rows"]:
        st.info("اول تحلیل را اجرا کن.")
    else:
        pick = st.selectbox("دارایی را انتخاب کن", [r["asset"] for r in res["rows"]])
        st.markdown(detail_card(next(x for x in res["rows"] if x["asset"] == pick)), unsafe_allow_html=True)


GLOSSARY = [
    ("سیگنال", "نتیجه‌ی تحلیل برای یک دارایی: خرید، صبر یا فروش. سیگنال «پیشنهاد» است، نه تضمین سود."),
    ("خرید", "همه‌ی فیلترها هم‌زمان تایید کرده‌اند و شرایط ورود نسبتاً مناسب است. فقط در این حالت کارت حد ضرر و مبلغ ورود نشان داده می‌شود."),
    ("صبر", "یعنی «الان وقت ورود نیست». معنی‌اش «بفروش» نیست. اگر ارز را نداری، وارد نشو؛ اگر داری، تا رسیدن به حد ضرر یا هدف نگهش دار."),
    ("فروش / خروج", "شرایط تکنیکال ضعیف است. اگر ارز را داری، به خروج یا کم کردن حجم فکر کن. (این ابزار معامله‌ی شورت پیشنهاد نمی‌دهد.)"),
    ("امتیاز", "عددی از منفی ۱۰۰ تا مثبت ۱۰۰ که اندیکاتورها و فاندامنتال و خبر را جمع می‌کند. بالاتر از ۳۰ مثبت، پایین‌تر از منفی ۳۰ منفی."),
    ("اطمینان", "درصدی که می‌گوید چند فیلتر هم‌زمان سیگنال را تایید کرده‌اند (بک‌تست، هم‌جهتی روزانه و هفتگی، تایید TradingView). هرچه بالاتر، قابل‌اعتمادتر؛ ولی ۱۰۰٪ یعنی تضمین نیست."),
    ("حد ضرر (Stop Loss)", "قیمتی که اگر ارز به آنجا برسد، می‌فروشی تا ضررت بیشتر نشود. مهم‌ترین ابزار حفظ سرمایه."),
    ("هدف (Take Profit)", "قیمتی که اگر ارز به آنجا برسد، سودت را برداشت می‌کنی."),
    ("مبلغ ورود", "مبلغی (به تومان) که پیشنهاد می‌شود برای خرید این ارز خرج کنی. طوری حساب شده که اگر حد ضرر بخورد، فقط درصد انتخابی‌ات از کل سرمایه را از دست بدهی. این همان «پول خرید» است، نه کل سرمایه."),
    ("تعداد واحد", "چند عدد از آن ارز را بخری. = مبلغ ورود ÷ قیمت هر واحد. این عدد را در فیلد «مقدار» سفارش صرافی وارد کن."),
    ("ریسک هر معامله", "حداکثر درصدی از کل سرمایه که حاضری در یک معامله از دست بدهی (پیش‌فرض ۱٪). مثال: سرمایه ۵۰ میلیون و ریسک ۱٪ یعنی حداکثر ضرر ۵۰۰ هزار تومان."),
    ("سقف هر معامله", "حداکثر سهمی از سرمایه که روی یک ارز می‌رود، حتی اگر حد ضرر خیلی نزدیک باشد؛ برای جلوگیری از تمرکز."),
    ("سقف ریسک کل", "مجموع ضرر احتمالی همه‌ی سیگنال‌ها اگر هم‌زمان حد ضرر بخورند. اگر بیشتر شود، مبلغ‌ها خودکار کم می‌شوند."),
    ("نرخ دلار", "قیمت هر دلار (تتر) به تومان. برای تبدیل سرمایه‌ی تومانی به دلار و نمایش نتیجه به تومان لازم است."),
    ("تتر (USDT)", "ارز دیجیتالی هم‌ارزش دلار. قیمت اغلب ارزها در دنیا بر پایه‌ی تتر است و ابزار هم تحلیل را روی همین قیمت انجام می‌دهد."),
    ("تایم‌فریم", "بازه‌ی زمانی هر کندل نمودار. این ابزار روزانه و هفتگی را بررسی می‌کند و برای معامله‌ی کوتاه‌مدت (دقیقه‌ای) ساخته نشده است."),
    ("کندل", "هر میله‌ی نمودار که قیمت باز شدن، بسته شدن، بالاترین و پایین‌ترین قیمت یک بازه را نشان می‌دهد."),
    ("روند صعودی / نزولی", "جهت کلی قیمت. صعودی یعنی قله‌ها و دره‌ها بالاتر می‌روند؛ نزولی برعکس."),
    ("میانگین متحرک (EMA)", "میانگین قیمت چند روز اخیر. ابزار از ۲۰، ۵۰ و ۲۰۰ روزه استفاده می‌کند؛ قیمت بالای آن‌ها و ترتیب درست‌شان نشانه‌ی روند صعودی است."),
    ("RSI", "شاخصی از ۰ تا ۱۰۰ برای سنجش شتاب قیمت. بالای ۷۰ (اشباع خرید): احتمالاً زیاد بالا رفته؛ زیر ۳۰ (اشباع فروش): احتمالاً زیاد پایین آمده."),
    ("اشباع خرید / فروش", "وضعیتی که قیمت خیلی سریع بالا یا پایین رفته و احتمال برگشت یا استراحت بیشتر است."),
    ("MACD", "تفاضل دو میانگین متحرک؛ مثبت‌شدنش و قوی‌شدنش نشانه‌ی شتاب صعودی است."),
    ("ADX", "قدرت روند (نه جهت آن). زیر ۲۰ یعنی روند ضعیف و سیگنال‌ها کم‌اعتبارترند؛ بالای ۲۵ یعنی روند قوی."),
    ("باند بولینگر", "کانالی دور قیمت که نوسان معمول را نشان می‌دهد. نزدیک باند پایین یعنی ارزان‌تر از حد معمول، نزدیک باند بالا یعنی گران‌تر."),
    ("Stoch RSI", "نسخه‌ی حساس‌تر RSI برای تشخیص زودتر اشباع خرید و فروش."),
    ("OBV", "شاخص حجم؛ نشان می‌دهد پول واقعاً دارد وارد ارز می‌شود یا خارج."),
    ("ATR", "میانگین نوسان روزانه‌ی قیمت. حد ضرر و هدف بر پایه‌ی آن حساب می‌شود تا با نوسان خود همان ارز هماهنگ باشد."),
    ("بک‌تست", "آزمودن همین سیگنال روی تاریخچه‌ی خود همان ارز: اگر در گذشته جواب نداده، امروز هم به آن اعتماد نمی‌شود."),
    ("نرخ موفقیت (win)", "از بین سیگنال‌های خرید گذشته، چند درصد بعد از ۱۰ روز سودده بوده‌اند."),
    ("TradingView", "پلتفرم معروف نمودار. ابزار نظر تجمیعی آن (جمع‌بندی ۲۶ اندیکاتور) را به‌عنوان تایید دوم می‌گیرد."),
    ("شاخص ترس و طمع", "عددی از ۰ تا ۱۰۰ برای حال و هوای کل بازار کریپتو. بالای ۸۰ (طمع شدید) یعنی اوج‌گیری و ریسک بالا؛ ابزار در این حالت خرید نمی‌دهد."),
    ("نقدشوندگی", "اینکه ارز را چقدر راحت و بی‌تغییر قیمت می‌شود خرید و فروخت. ارزهای کم‌حجم خطرناک‌ترند."),
    ("سفارش محدود (Limit)", "سفارشی که با قیمت دلخواه خودت ثبت می‌کنی و فقط در همان قیمت یا بهتر اجرا می‌شود."),
    ("سفارش بازار (Market)", "خرید یا فروش فوری با بهترین قیمت موجود؛ سریع است ولی ممکن است قیمت اجرا کمی بدتر از انتظار باشد."),
    ("حد ضرر محدود (Stop-Limit)", "سفارشی که وقتی قیمت به «قیمت تریگر» رسید فعال می‌شود و با «قیمت حد» اجرا می‌گردد."),
    ("OCO", "ثبت هم‌زمان دو سفارش (هدف و حد ضرر) که با اجرای یکی، دیگری خودکار لغو می‌شود. در همه‌ی صرافی‌ها نیست."),
    ("لغزش قیمت (Slippage)", "اختلاف قیمت پیش‌بینی‌شده با قیمت واقعی اجرا، به‌خصوص در بازار پرنوسان یا سفارش بازار."),
    ("کارمزد", "درصد کوچکی که صرافی از هر خرید و فروش برمی‌دارد. در حساب سود و زیان هم حساب کن."),
    ("پامپ و دامپ", "بالا رفتن و ریزش ناگهانی و مصنوعی قیمت؛ معمولاً در ارزهای کوچک. دلیل دیگری برای فاصله گرفتن از سیگنال‌های کانال‌های ناشناس."),
    ("تعهدی (مارجین)", "معامله‌ی اهرمی: با وثیقه‌ی کوچک (مارجین) پوزیشن بزرگ‌تری باز می‌کنی. هم سود و هم زیان چند برابر می‌شود و امکان شورت هم دارد."),
    ("اهرم (Leverage)", "ضریبی که حجم پوزیشن را نسبت به وثیقه بزرگ می‌کند. اهرم ۳× یعنی هر ۱٪ حرکت قیمت، ۳٪ سود یا زیان روی وثیقه."),
    ("لانگ (Long)", "خرید به امید بالا رفتن قیمت، در تعهدی."),
    ("شورت (Short)", "فروش (قرضی) به امید پایین آمدن قیمت؛ اگر قیمت بالا برود ضرر می‌کنی و در تئوری ضرر محدود نیست، پس حد ضرر حتماً لازم است."),
    ("مارجین (وثیقه)", "پولی که برای باز کردن پوزیشن تعهدی بلوکه می‌شود."),
    ("قیمت لیکوئید", "قیمتی که اگر بهش برسی، صرافی پوزیشن را اجباری می‌بندد و مارجین از دست می‌رود. حد ضرر باید خیلی زودتر از آن فعال شود."),
    ("هزینه‌ی نگهداری پوزیشن (Funding)", "هزینه‌ی دوره‌ای نگه‌داشتن پوزیشن اهرمی در صرافی. شرایطش را در صرافی خودت بخوان."),
    ("Short squeeze", "بالا رفتن ناگهانی قیمت که شورت‌ها را مجبور به بستن می‌کند و شتاب بالا رفتن را بیشتر می‌کند؛ خطر اصلی شورت."),
    ("کندل بسته‌شده", "کندلی که زمانش تمام شده است. ابزار فقط روی این کندل‌ها تصمیم می‌گیرد تا سیگنال وسط روز عوض نشود."),
    ("TVL", "ارزش دارایی‌های قفل‌شده در یک پروتکل دیفای؛ نشانه‌ی استفاده‌ی واقعی از پروژه."),
    ("FDV", "ارزش بازار با فرض در گردش بودن همه‌ی توکن‌ها. اگر خیلی بیشتر از ارزش بازار فعلی باشد، یعنی توکن‌های زیادی هنوز آزاد نشده‌اند."),
    ("رقیق‌شدن", "افزایش عرضه‌ی در گردش با آزادسازی توکن‌ها که معمولاً فشار فروش می‌آورد."),
    ("ارزش بازار به TVL", "اگر زیر ۱ باشد یعنی ارزش بازار از دارایی قفل‌شده کمتر است (ارزان‌تر)، اگر خیلی بالا باشد یعنی گران نسبت به استفاده."),
    ("کامیت (Commit)", "هر بار که توسعه‌دهنده‌ها کد پروژه را به‌روز می‌کنند؛ تعداد آن نشانه‌ی فعال بودن توسعه است."),
    ("کارمزد رفت‌وبرگشت", "مجموع کارمزد باز کردن و بستن یک معامله. در معامله‌ی کوتاه‌مدت سهم بزرگی از سود را می‌خورد؛ ابزار پیش‌فرض ۰٫۵٪ فرض می‌کند و می‌توانی عدد واقعی صرافی‌ات را بدهی."),
    ("اسکالپ و معامله‌ی ساعتی", "معامله‌ی خیلی کوتاه (دقیقه تا چند ساعت). کارمزد و نوسان تصادفی در آن اثر بزرگی دارند و بیشتر معامله‌گران خرد در آن ضرر می‌کنند."),
    ("قانون ضرر روزانه", "تعیین سقف ضرر در یک روز (مثلاً ۳٪ سرمایه) و متوقف کردن معامله بعد از رسیدن به آن، برای جلوگیری از جبران عصبی."),
    ("FOMC", "کمیته‌ی بازار باز فدرال رزرو آمریکا که نرخ بهره را تعیین می‌کند. روز اعلام تصمیم، بازارها نوسان شدید دارند."),
    ("NFP و CPI", "گزارش اشتغال (NFP) و شاخص قیمت مصرف‌کننده یا تورم (CPI)؛ دو گزارش مهم آمریکا که معمولاً نوسان ناگهانی ایجاد می‌کنند."),
    ("آنچین (On-chain)", "داده‌ی ثبت‌شده روی خود بلاک‌چین، مثل جابه‌جایی کوین‌ها به صرافی‌ها."),
    ("نتفلو صرافی‌ها (Netflow)", "ورودی منهای خروجی کوین‌ها به صرافی‌ها. مثبت = ورود بیشتر (فشار فروش)، منفی = خروج بیشتر (انباشت)."),
    ("نرخ فاندینگ (Funding)", "پرداخت دوره‌ای بین لانگ‌ها و شورت‌ها در قراردادهای دائمی. خیلی مثبت یعنی لانگ‌ها شلوغ‌اند."),
    ("ریسک رویداد", "خطر نوسان ناگهانی اطراف رویدادهای اقتصادی مهم؛ ابزار در این بازه سیگنال کوتاه‌مدت جدید نمی‌دهد."),
    ("DCA (میانگین‌گیری زمانی)", "تقسیم سرمایه به قسط‌های مساوی و خرید در فواصل ثابت زمانی، برای کم کردن ریسک زمان‌بندی بد."),
    ("مومنتوم (Momentum)", "گرایش دارایی‌هایی که اخیراً قوی بوده‌اند به ادامه‌ی حرکت."),
    ("روندیابی (Trend Following)", "استراتژی همراهی با روند: خرید در روند صعودی و خروج با شکست روند."),
    ("شکست دانچیان (Donchian)", "ورود با شکست بالاترین قیمت N روز اخیر و خروج با شکست کف M روز اخیر (روش لاک‌پشت‌ها)."),
    ("بیشترین افت (Max Drawdown)", "بدترین کاهش سرمایه از یک قله تا کف بعدی. معیار اصلی تحمل‌پذیری یک استراتژی."),
    ("بازتوازن (Rebalancing)", "برگرداندن دوره‌ای تقسیم سرمایه به نسبت‌های هدف با فروش بخش برنده و تقویت بخش عقب‌مانده."),
    ("هسته و اقماری (Core‑Satellite)", "بخش بزرگ سرمایه در دارایی‌های اصلی و کم‌ریسک‌تر، بخش کوچک در معاملات فعال."),
    ("مارتینگل", "دو برابر کردن حجم بعد از ضرر؛ روشی بسیار خطرناک که باید از آن پرهیز کرد."),
    ("حباب / اختلاف قیمت", "فرق قیمت تومانی یک ارز در صرافی ایرانی با قیمت دلاری ضرب در نرخ دلار. گاهی چند درصد است."),
]


def guide():
    with st.expander("🚀 شروع سریع (۵ قدم)", expanded=True):
        st.markdown("""
<div class="step"><i>۱</i><span>در «تنظیمات من» سرمایه‌ات را (به تومان) و ریسک هر معامله را وارد کن. پیش‌فرض ۱٪ محتاطانه و مناسب است.</span></div>
<div class="step"><i>۲</i><span>دکمه‌ی «شروع تحلیل» را بزن و ۱ تا ۳ دقیقه صبر کن.</span></div>
<div class="step"><i>۳</i><span>اگر سیگنال «خرید» بود، کارتش را بخوان: قیمت، حد ضرر، هدف، مبلغ ورود و حداکثر زیان. اگر نبود، یعنی «صبر».</span></div>
<div class="step"><i>۴</i><span>سفارش را در صرافی ثبت کن و <b>همان لحظه حد ضرر هم بگذار</b> (جزئیاتش در «چطور سفارش بدهم؟»).</span></div>
<div class="step"><i>۵</i><span>روزی یک بار تحلیل را تکرار کن؛ بیشتر از این فایده‌ای ندارد.</span></div>
""", unsafe_allow_html=True)

    with st.expander("🧠 برنامه چطور کار می‌کند؟"):
        st.markdown("""
برنامه برای هر دارایی این مراحل را پشت سر هم انجام می‌دهد:

1. **گرفتن قیمت:** تاریخچه‌ی قیمت روزانه از نوبیتکس (یا صرافی‌های بین‌المللی).
2. **اندیکاتورها:** هفت شاخص تکنیکال (میانگین‌های متحرک، ADX، MACD، RSI، بولینگر، Stoch RSI، OBV) روی نمودار **روزانه و هفتگی**.
3. **بک‌تست:** سیگنال‌های خرید گذشته‌ی همان ارز را می‌آزماید. اگر در گذشته جواب نداده، امروز هم قبول نمی‌شود.
4. **تایید بیرونی:** نظر تجمیعی TradingView و شاخص ترس و طمع بازار.
5. **فاندامنتال و خبر (ساده):** نقدشوندگی ارز و تیترهای خبری مرتبط.
6. **تصمیم:** همه‌ی این‌ها در یک امتیاز و در نهایت «خرید / صبر / فروش» جمع می‌شود.
7. **مدیریت ریسک:** حد ضرر، هدف و مبلغ ورود را متناسب با سرمایه‌ی خودت حساب می‌کند.

برنامه عمداً **سخت‌گیر** است: ترجیح می‌دهد ده فرصت را از دست بدهد ولی یک سیگنال بد ندهد.
""")

    with st.expander("🚦 «خرید»، «صبر» و «فروش» یعنی چه؟"):
        st.markdown("""
**🟢 خرید:** همه‌ی این‌ها هم‌زمان برقرارند: **ارز در روند صعودی است و در حال ریزش نیست**، امتیاز بالا، بک‌تست همان ارز قابل اعتماد، روزانه و هفتگی هم‌جهت،
تایید TradingView و نبودن طمع شدید در بازار. فقط اینجا کارت حد ضرر و مبلغ ورود نشان داده می‌شود.

**⚪ صبر:** یعنی «الان وقت ورود نیست»، نه «بفروش». سه دلیل رایج دارد:
- امتیاز کافی نیست و بازار جهت مشخصی ندارد.
- امتیاز خوب است ولی یک فیلتر تایید نکرده. دلیلش در لیست «صبر» زیر اسم ارز نوشته می‌شود
  (مثلاً «بک‌تست قابل اعتماد نیست» یا «بازار در طمع شدید است»).
- بازار در حالت خنثی است.

اگر ارز را نداری: وارد نشو. اگر داری: با حد ضرر و هدف خودت نگهش دار.

**🔴 فروش / خروج:** شرایط تکنیکال ضعیف است. **فقط برای کسی است که آن ارز را دارد** و به خروج یا کم کردن حجم فکر می‌کند.
اگر ارز را نداری، این سیگنال کاری از تو نمی‌خواهد؛ نخرش. در اسپات از ریزش سود نمی‌بری؛ ریزش را فقط در تعهدی (شورت) می‌شود معامله کرد (تب «تعهدی»)، که ریسک بسیار بیشتری دارد.

> بیشتر روزها نتیجه‌ی بیشتر ارزها «صبر» است و این کاملاً طبیعی است. صبر هم یک تصمیم معاملاتی درست است.
""")

    with st.expander("⏰ کی بخرم؟ کی بفروشم؟"):
        st.markdown("""
**کی بخرم؟** فقط وقتی سیگنال «خرید» دیدی، و این شرایط را چک کن:
- قیمت فعلی هنوز نزدیک «قیمت ورود» کارت است. اگر قیمت از نصف راه تا هدف هم گذشته، دیر شده؛ نخر.
- مبلغ را بیشتر از «مبلغ ورود» کارت نکن.
- حد ضرر را همان لحظه ثبت کن.

**کی بفروشم؟** فقط در این سه حالت:
1. قیمت به **حد ضرر** رسید: بفروش و ضرر کوچک را بپذیر. این شکست ابزار نیست؛ هزینه‌ی طبیعی معامله است.
2. قیمت به **هدف** رسید: همه یا بخشی را بفروش و سود را بردار.
3. در تحلیل‌های بعدی ارزی که داری «فروش / خروج» شد: به خروج فکر کن.

**نفروش** فقط چون چند درصد افت کرده یا ترسیده‌ای؛ برای همین حد ضرر گذاشته‌ای.

**چند بار تحلیل کنم؟** روزی یک بار (مثلاً صبح). تحلیل روی کندل روزانه است و بیشتر تکرار کردن فقط نویز می‌آورد.
""")

    with st.expander("💵 چرا نرخ دلار لازم است؟"):
        st.markdown("""
بدون نرخ دلار، برنامه نمی‌تواند تومان تو را به دلار تبدیل کند، پس نمی‌تواند مبلغ ورود را درست حساب کند. دلیلش:

1. **تحلیل به دلار (تتر) انجام می‌شود:** بازار جهانی ارزهای دیجیتال بر پایه‌ی دلار است و نمودارها و اندیکاتورها همان‌جا شکل می‌گیرند.
2. **سرمایه و نتیجه‌ی تو به تومان است:** برای اینکه بگوییم «۱۵ میلیون تومان وارد شو و حد ضررت فلان تومان است»، باید دلار ↔ تومان تبدیل شود.
3. **مبلغ ورود از روی سرمایه‌ی دلاری حساب می‌شود:** نسبت سرمایه به فاصله‌ی حد ضرر، به دلار حساب شده و بعد به تومان برمی‌گردد.

**چه نرخی را وارد کنم؟** نرخ لحظه‌ای **تتر (USDT) به تومان** در صرافی‌ات (نه دلار رسمی). برنامه به‌صورت خودکار آن را از نوبیتکس می‌گیرد؛ اگر نگرفت، خودت وارد کن.

نکته: اگر نرخ دلار تغییر کند، **مبلغ‌های تومانی** تغییر می‌کنند، ولی **سیگنال خرید/صبر/فروش** (که دلاری است) تغییری نمی‌کند.
""")

    with st.expander("🛒 چطور سفارش بدهم؟ (مرحله به مرحله)"):
        st.markdown("""
**قبل از شروع:** قیمت تومانی ارز در صرافی‌ات را با «قیمت فعلی» کارت مقایسه کن. چون بازار تومانی و تتری ممکن است
چند درصد اختلاف داشته باشند، اگر اختلاف زیاد بود با قیمت واقعی صرافی دوباره حساب کن (یا نخر).

**مرحله‌ها:**
1. وارد صرافی شو و بازار همان ارز را باز کن (مثلاً بازار تومانی، یا تتری).
2. نوع سفارش را **محدود (Limit)** بگذار. قیمت: همان «قیمت ورود» کارت یا کمی پایین‌تر.
   سفارش «بازار» فوری است ولی ممکن است گران‌تر بخری.
3. مقدار = «تعداد واحد» کارت (که برنامه همان را نشان می‌دهد). یعنی «مبلغ ورود» ÷ قیمت. مثال: مبلغ ۱۵ میلیون تومان و قیمت هر واحد ۳۰۰ هزار تومان ⇒ ۵۰ واحد.
4. بعد از اینکه سفارش خرید **پر شد**، فوراً **حد ضرر** بگذار: سفارش «حد ضرر محدود (Stop-Limit)»؛
   قیمت تریگر = «حد ضرر» کارت، و قیمت حد کمی پایین‌تر (مثلاً نیم درصد) تا حتماً اجرا شود.
5. سفارش **فروش محدود** در قیمت «هدف» کارت بگذار.
   اگر صرافی‌ات **OCO** دارد، حد ضرر و هدف را با هم ثبت کن (با اجرای یکی، دیگری لغو می‌شود).
6. بعد از ثبت، چک کن هر دو سفارش در «سفارش‌های باز» دیده می‌شوند.

**قوانین مهم:**
- حد ضرر را هرگز پایین‌تر نبر و برنداشتن آن را «صبر» حساب نکن.
- اگر صرافی‌ات سفارش حد ضرر ندارد، هشدار قیمتی بگذار و دستی بفروش؛ ولی این خطرناک‌تر است.
- کارمزد صرافی و لغزش قیمت را هم در حساب سود و زیان لحاظ کن.
- اگر پیش از ورود، قیمت به حد ضرر یا هدف رسید، سیگنال باطل است.
""")

    with st.expander("❓ سوال‌های پرتکرار"):
        st.markdown("""
**چرا هیچ سیگنال خریدی نیست؟** چون ابزار سخت‌گیر است و فقط وقتی همه‌ی فیلترها تایید کنند «خرید» می‌دهد. روزهای بدون سیگنال طبیعی‌اند.

**چرا ارز در حال ریزش را نمی‌خرد؟** چون در معامله‌ی اسپات فقط با بالا رفتن قیمت سود می‌کنی. ابزار خرید را فقط وقتی می‌دهد که قیمت بالای میانگین ۵۰ روزه باشد، روند صعودی باشد و در ۷ روز اخیر بیش از ۵٪ افت نکرده باشد.

**سیگنال «فروش» به درد من نمی‌خورد؟** اگر آن ارز را نداری، نه. فقط برای کسی است که دارد و می‌خواهد خارج شود.

**حد ضرر خورد؛ یعنی ابزار اشتباه کرد؟** نه. هیچ سیگنالی صددرصد نیست. حد ضرر برای همین است که اشتباه‌ها کوچک بمانند.

**چرا قیمت با صرافی‌ام فرق دارد؟** تحلیل روی قیمت دلاری است و قیمت تومانی صرافی‌ها حباب و اختلاف دارد. با قیمت واقعی صرافی دوباره حساب کن.

**می‌توانم همه‌ی سرمایه را روی یک سیگنال بگذارم؟** نه. «سقف هر معامله» دقیقاً برای جلوگیری از همین کار است.

**چرا بعضی ارزها در لیست نیستند؟** فقط ارزهایی که در نوبیتکس (یا صرافی‌های بین‌المللی) داده‌ی کافی دارند تحلیل می‌شوند.

**طلا چطور؟** طلا هم با همان روش تکنیکال تحلیل می‌شود؛ ولی قیمت سکه و طلای ایران حباب و عوامل داخلی دارد که ابزار نمی‌بیند.
""")

    with st.expander("⚠️ محدودیت‌ها و هشدار مهم"):
        st.markdown("""
- هیچ ابزاری آینده را پیش‌بینی نمی‌کند؛ بک‌تست گذشته سود آینده را تضمین نمی‌کند و **ریسک صفر وجود ندارد**.
- حد ضرر نزدیک‌تر یعنی ضرر هر معامله کمتر، اما دفعات بیشتری فعال می‌شود.
- اخبار ناگهانی (هک، قانون جدید، قطع شدن صرافی) را هیچ اندیکاتوری نمی‌بیند.
- در شرایط حاد ممکن است حد ضرر دقیقاً در قیمت دلخواه اجرا نشود.
- سیگنال کانال‌های تلگرامی عمداً استفاده نشده؛ منبعشان قابل راستی‌آزمایی نیست.
- فقط پولی وارد کن که تحمل از دست دادنش را داری.
- **این ابزار مشاور مالی نیست؛ تصمیم و مسئولیت نهایی با خودت است.**
""")

    with st.expander("📒 «معاملات من» چطور کار می‌کند؟"):
        st.markdown("""
سیگنال‌ها لحظه‌ای‌اند و ممکن است در تحلیل بعدی عوض شوند، ولی **معامله‌ای که خریدی باید با حد ضرر و هدف خودش پیگیری شود**.
برای همین تب «معاملات من» را ساختیم:

1. بعد از خرید در صرافی، زیر کارت دکمه‌ی **«خریدمش؛ ثبت در معاملات من»** را بزن.
2. در تب «معاملات من» دکمه‌ی **«به‌روزرسانی قیمت‌ها»** را بزن تا قیمت لحظه‌ای گرفته شود.
3. وضعیت هر معامله نشان داده می‌شود: **در جریان**، **به حد ضرر رسید**، **به هدف رسید** و برای تعهدی **نزدیک لیکوئید**.
4. اگر تحلیل جدید برای ارزی که داری «فروش / خروج» داد، هشدار می‌گیری.
5. وقتی معامله را در صرافی بستی، آن را از لیست حذف کن.

**کجا ذخیره می‌شود؟** معاملات در «لینک برنامه» روی همین گوشی ذخیره می‌شود و روی هیچ سروری نیست. پس همیشه از همان لینک
(یا آیکن صفحه‌ی اصلی) وارد شو و گاهی از «پشتیبان‌گیری» فایل بگیر. اگر حافظه‌ی مرورگر پاک شود یا لینک عوض شود، لیست از بین می‌رود.

> این برنامه خودش سفارش ثبت **نمی‌کند**؛ فقط یادآوری و پیگیری است. ثبت سفارش و حد ضرر در صرافی با خودت است.
""")

    with st.expander("⚡ تعهدی (اهرمی) چیست و ابزار چه می‌کند؟"):
        st.markdown("""
**تعهدی (مارجین)** یعنی با یک وثیقه‌ی کوچک (مارجین) پوزیشن بزرگ‌تری باز می‌کنی. دو حالت دارد:
- **لانگ:** خرید به امید بالا رفتن قیمت.
- **شورت:** فروش به امید پایین آمدن قیمت. تنها راهی که در ریزش هم می‌شود سود کرد.

**اهرم** سود و زیان را هم چند برابر می‌کند. اگر قیمت خلاف پیش‌بینی بروی و به **قیمت لیکوئید** برسد، صرافی پوزیشن را اجباری می‌بندد و **کل مارجین از دست می‌رود**.

**ابزار چطور ایمنی را بالا می‌برد؟**
- حجم پوزیشن طوری حساب می‌شود که اگر حد ضرر بخورد فقط «ریسک هر معامله» از کل سرمایه از دست برود (نه کل مارجین).
- **اهرم عمداً پایین** است و هرگز بیشتر از سقف انتخابی تو (پیش‌فرض ۳×) نمی‌شود.
- اهرم طوری انتخاب می‌شود که **قیمت لیکوئید حداقل ۲ برابر دورتر از حد ضرر** باشد.
- **شورت از لانگ سخت‌گیرتر است:** روند نزولی مشخص، بک‌تست مخصوص شورت، هم‌جهتی روزانه و هفتگی، تایید TradingView،
  نبودن ترس شدید در بازار (احتمال برگشت) و قوی نبودن فاندامنتال.

**قوانین ایمنی:**
1. هرگز بدون حد ضرر.
2. ریسک هر معامله را ۱٪ یا کمتر نگه دار.
3. پوزیشن تعهدی را چند روز بی‌نظارت رها نکن؛ هزینه‌ی نگهداری دارد و شورت ممکن است ناگهان بالا برود (Short squeeze).
4. قیمت لیکوئید و مارجین در ابزار **تقریبی** است؛ عدد دقیق را در صرافی خودت ببین.
5. اگر تعهدی را نمی‌شناسی، اول با مبلغ خیلی کوچک تمرین کن.

**صادقانه:** سیگنال شورت روی داده‌ی کمتری آزموده می‌شود و کاملاً قابل‌اعتماد نیست. تعهدی ریسک واقعی از دست دادن کل مارجین دارد.
""")

    with st.expander("📊 فاندامنتال چطور سنجیده می‌شود؟"):
        st.markdown("""
فاندامنتال ۳۰٪ از امتیاز نهایی را می‌سازد و از چند معیار جمع می‌شود (هر معیاری که برای آن ارز داده دارد):

- **نقدشوندگی:** حجم معاملات روزانه نسبت به ارزش بازار.
- **رقیق‌شدن:** چه درصدی از کل توکن‌ها در گردش است (FDV). هرچه کمتر، خطر فشار فروش از آزادسازی توکن‌ها بیشتر.
- **اندازه و رتبه:** پروژه‌های خیلی کوچک پرریسک‌ترند.
- **وضعیت بلندمدت:** تغییر ۲۰۰ روزه، فاصله از اوج تاریخی و داغ‌بودن بیش‌ازحد رشد ماه اخیر.
- **TVL (برای پروژه‌های دیفای):** دارایی قفل‌شده در پروتکل و نسبت ارزش بازار به آن.
- **فعالیت توسعه‌دهنده:** تعداد کامیت‌های چهار هفته‌ی اخیر (فقط برای کاندیدها، به‌خاطر محدودیت سرعت).

**اثر در تصمیم:** فاندامنتال ضعیف جلوی «خرید» را می‌گیرد و فاندامنتال قوی جلوی «شورت» را. در تب «جزئیات» دلیل هر عدد نوشته شده است.

**محدودیت:** تیم، شراکت‌ها، ریسک حقوقی و جدول دقیق آزادسازی توکن‌ها را ابزار نمی‌بیند. همه‌ی ارزها هم TVL و داده‌ی توسعه ندارند.
قبل از خرید، پروژه را خودت بخوان یا اسمش را از Claude بپرس تا بررسی کند.
""")

    with st.expander("🔁 چرا سیگنال یک ارز عوض می‌شود یا ناپدید می‌شود؟"):
        st.markdown("""
اگر ارزی را دیدی که «خرید» بود و بعد از چند ساعت دیگر نبود، با اینکه قیمتش تغییر نکرده، چند دلیل ممکن است داشته باشد:

1. **کندل نیمه‌کاره:** قبلاً تحلیل روی کندل امروز (که هنوز تمام نشده) هم حساب می‌شد و در طول روز تغییر می‌کرد. **حالا فقط روی کندل‌های بسته‌شده** تصمیم گرفته می‌شود؛ پس سیگنال در طول روز ثابت می‌ماند.
2. **تایید بیرونی:** نظر TradingView، شاخص ترس و طمع و اخبار لحظه‌ای‌اند و ممکن است عوض شوند.
3. **فیلترهای سخت‌گیرانه:** روند صعودی، ریزش ۷ روزه و فاندامنتال ممکن است ارز را از «خرید» به «صبر» ببرند.
4. **تعداد ارز:** اگر «تعداد ارز» کم باشد یا رتبه‌ها عوض شوند، ممکن است ارز اصلاً در لیست تحلیل نباشد.

**راه‌حل:** اگر خریدی، همان لحظه در «معاملات من» ثبت کن تا مستقل از تحلیل‌های بعدی پیگیری شود. ارزهایی که قبلاً «خرید» بودند ولی الان نیستند، در لیست
«سیگنال‌های خرید قبلی که الان نیستند» (تب اسپات) با دلیلشان دیده می‌شوند (فقط تا وقتی صفحه را نبسته‌ای).
""")

    with st.expander("⏱ معامله‌ی کوتاه‌مدت (ساعتی و روزانه)"):
        st.markdown("""
**تب «کوتاه‌مدت» چه می‌کند؟** همان منطق را روی کندل‌های **۱ ساعته** یا **۴ ساعته** اجرا می‌کند، با حد ضرر و هدف نزدیک‌تر
(۱٫۵ و ۲٫۵ برابر نوسان) و بک‌تست روی افق چند ساعت تا یک روز.

**چرا سخت‌تر است؟**
- **کارمزد:** هر معامله دو بار (باز و بسته) کارمزد دارد. در معاملات کوتاه، کارمزد سهم بزرگی از سود احتمالی است.
  برای همین ابزار فقط وقتی سیگنال می‌دهد که هدف حداقل ۴ برابر کارمزد رفت‌وبرگشت باشد و بک‌تست **بعد از کارمزد** هم جواب داده باشد.
- **نوسان تصادفی:** در بازه‌ی کوتاه، قیمت بیشتر شبیه نویز است تا روند؛ سیگنال‌ها کم‌اعتمادترند.
- **داده‌ی کم برای بک‌تست:** ۱۰۰۰ کندل ساعتی فقط حدود ۴۰ روز است؛ پس تعداد سیگنال‌های آزمون‌شده کمتر و اطمینان کمتر است.
- **فشار روانی:** معامله‌ی زیاد، ضرر انتقامی و بی‌توجهی به حد ضرر، دلیل اصلی ضرر آدم‌هاست.

**قوانین پیشنهادی:**
1. کارمزد واقعی صرافی‌ات را در «تنظیمات پیشرفته» وارد کن.
2. حداکثر ۳ معامله در روز؛ اگر ۳٪ سرمایه ضرر کردی، همان روز تمام.
3. حد ضرر را همان لحظه ثبت کن و عقب نبر.
4. سیگنال ساعتی را بعد از چند ساعت کهنه حساب کن و دوباره تحلیل بزن.
5. تعهدی نوبیتکس: طبق اطلاعات منتشرشده، موقعیت تا پایان همان روز معتبر است و بعدش خودکار تمدید می‌شود (با کارمزد تمدید و سهم استخر از سود)؛
   پس معامله‌ی روزانه را قبل از ساعت ۲۴ ببند. اگر قصد نگه‌داشتن چندروزه داری، هزینه‌ی تمدید را حساب کن.
6. اگر سیگنالی نبود، معامله نکن. «هیچ سیگنالی نیست» جواب درستی است.
""")

    with st.expander("🔔 اعلان (نوتیف) برای وقت ورود"):
        st.markdown("""
برنامه‌ی Streamlit وقتی بسته است اجرا نمی‌شود، پس خودش نمی‌تواند اعلان بدهد. راه‌حل: یک **اسکنر خودکار** روی GitHub Actions
(رایگان) که **هر ساعت** ارزها را بررسی می‌کند و **فقط وقتی سیگنال تازه** بود پیام می‌فرستد. فایل‌هایش: `scan.py`،
`requirements-scan.txt` و `.github/workflows/scan.yml`.

**راه‌اندازی (یک‌بار):**
1. **ساخت ربات در «بله» (بدون VPN):** در بله به **@botfather** پیام بده، یک ربات بساز و **توکن** را بگیر. بعد به ربات خودت برو و «شروع» (/start) را بزن.
   سپس در Safari این آدرس را باز کن (به‌جای TOKEN توکن را بگذار): `https://tapi.bale.ai/botTOKEN/getUpdates`
   در جوابی که می‌آید دنبال `"chat":{"id":` بگرد؛ عدد جلویش **شناسه‌ی چت** (CHAT_ID) توست.
   **اگر پیام نیامد:** ممکن است بله از سرورهای خارج از ایران (که GitHub از آن‌ها اجرا می‌شود) جواب ندهد؛ آن‌وقت تلگرام (@BotFather) یا اپ **ntfy** (یک نام موضوع دلخواه) را امتحان کن.
2. در GitHub مخزن: **Settings ← Secrets and variables ← Actions ← New repository secret** و این‌ها را بساز:
   `BALE_TOKEN` و `BALE_CHAT_ID` (یا `TELEGRAM_TOKEN` و `TELEGRAM_CHAT_ID` یا `NTFY_TOPIC`)،
   `CAPITAL_TOMAN` (سرمایه)، `USD_RATE` (نرخ تتر امروز) و در صورت تمایل `RISK_PCT`، `FEE_PCT`، `MAX_LEV`، `MODE` (`spot` یا `margin`).
3. `scan.py` و `requirements-scan.txt` را با **Upload files** آپلود کن. فایل workflow را باید با **Add file ← Create new file** بسازی: در کادر نام بنویس `.github/workflows/scan.yml` (با اسلش پوشه ساخته می‌شود) و متن `scan.yml` را داخلش paste کن.
   اگر می‌خواهی «فرصت‌های احتمالی (تایید ناقص)» هم اعلان شوند، Secret به نام `ALERT_SOFT` با مقدار `1` بساز.
4. تب **Actions** را باز کن، فعالش کن و یک بار **Run workflow** را بزن. اگر پیام «اسکنر فعال شد» نیامد، لاگ را ببین.

**نکته‌ها:** نرخ تتر را گاهی در `USD_RATE` به‌روز کن. سیگنال یک ارز تا ۶ ساعت تکرار نمی‌شود. اگر داده‌ای نگیرد، یک پیام خطا می‌فرستد.
اعلان هم مثل برنامه توصیه‌ی مالی نیست؛ فقط یادآوری است.
""")

    with st.expander("📅 رویدادهای مهم، فدرال رزرو و اخبار"):
        st.markdown("""
**چرا مهم است؟** اعلام نرخ بهره‌ی فدرال رزرو (FOMC) و گزارش‌هایی مثل اشتغال و تورم باعث نوسان شدید و ناگهانی می‌شود؛
در معامله‌ی ساعتی و تعهدی این نوسان می‌تواند حد ضرر را رد کند یا به لیکوئید برسد.

**ابزار چه می‌کند؟**
- تاریخ تصمیم‌های FOMC (طبق تقویم رسمی فدرال رزرو؛ ۲۰۲۷ موقت است) و گزارش اشتغال (تقریبی) را می‌داند و بالای صفحه هشدار می‌دهد (به وقت تهران).
- از ۳ ساعت قبل تا ۱٫۵ ساعت بعد از این رویدادها **سیگنال کوتاه‌مدت و تعهدی جدید نمی‌دهد.**
- اخبار را از چند منبع می‌خواند (Cointelegraph، CoinDesk، Decrypt، CryptoSlate، Bitcoin Magazine و اطلاعیه‌های رسمی فدرال رزرو)،
  خبرهای تازه‌تر وزن بیشتری دارند و تیترهای هر ارز در «جزئیات» دیده می‌شود. «فضای کلان» از تیترهای مربوط به نرخ بهره، تورم و تعرفه حساب می‌شود.

**محدودیت:** تحلیل خبر بر پایه‌ی کلمات کلیدی است و معنی و اهمیت واقعی خبر را نمی‌فهمد. تاریخ گزارش تورم (CPI) هنوز اضافه نشده؛ خودت قبل از معامله
تقویم اقتصادی را ببین. خبر ناگهانی (هک، قانون جدید) را هیچ ابزاری از قبل نمی‌داند.
""")

    with st.expander("🔗 آنچین، فاندینگ و CryptoQuant"):
        st.markdown("""
**آنچین (On-chain)** یعنی داده‌ی خود بلاک‌چین، مثل اینکه کوین‌ها دارند وارد صرافی‌ها می‌شوند (احتمال فروش) یا از آن‌ها خارج می‌شوند (انباشت).

- **CryptoQuant:** اگر در «تنظیمات پیشرفته» کلید API خودت را بدهی، ابزار **نتفلو صرافی‌ها** را برای **BTC و ETH** می‌خواند.
  ورود زیاد به صرافی‌ها خرید را و خروج زیاد از آن‌ها شورت را متوقف می‌کند. نیاز به حساب CryptoQuant دارد و پوشش پلن رایگان محدود است؛ اگر داده نیامد، ابزار بی‌صدا ادامه می‌دهد.
  برای بقیه‌ی ارزها داده‌ی آنچین استفاده نمی‌شود.
- **فاندینگ (OKX):** در تب کوتاه‌مدت، نرخ فاندینگ قراردادهای دائمی را هم می‌خواند. فاندینگ خیلی بالا یعنی لانگ‌ها شلوغ‌اند و خرید متوقف می‌شود؛
  خیلی منفی یعنی شورت‌ها شلوغ‌اند و شورت متوقف می‌شود.
""")

    with st.expander("⚡ ارزهای تعهدی نوبیتکس"):
        st.markdown("""
همه‌ی ارزها در تعهدی نوبیتکس فعال نیستند؛ نوبیتکس بر اساس حجم معامله و ریسک تعیین می‌کند. در تب «تعهدی» فقط ارزهایی نشان داده می‌شوند که
طبق خبرهای منتشرشده فعالند: **BTC، ETH، XRP، DOGE، ADA، SOL، SHIB، CHZ، ZEC، XAUT** (تا ضریب ۱۰) و **API3، MAGIC، RNDR، DYDX، LDO** (ضریب ۵).

این فهرست ممکن است عوض شده باشد. اگر ارز دیگری را در صرافی‌ات برای تعهدی دیدی، در «تنظیمات پیشرفته ← ارزهای تعهدی دیگر» اضافه کن.
ارزی که در لیست نیست، سیگنال تعهدی نمی‌گیرد (ولی در اسپات تحلیل می‌شود). **XAUT** توکن طلاست و راهی برای معامله‌ی طلا در تعهدی است.
""")

    with st.expander("🧭 تب «استراتژی» چطور کار می‌کند؟"):
        st.markdown("""
۱. سرمایه، افق زمانی، تحمل ریسک و تجربه‌ات را انتخاب می‌کنی.
۲. برنامه وضعیت بازار را از روند BTC می‌خواند (صعودی، خنثی، نزولی).
۳. سرمایه را به چهار بخش تقسیم می‌کند: **ذخیره‌ی نقد**، **هسته‌ی بلندمدت (DCA)**، **سوینگ** و **کوتاه‌مدت/تعهدی**.
۴. برای هر بخش می‌گوید چه کنی: چند قسط، هر قسط چقدر، چند معامله‌ی هم‌زمان، ریسک هر معامله و سقف ضرر روزانه.
۵. استراتژی‌های کلاسیک را روی داده‌ی واقعی BTC و ETH آزمون می‌کند تا ببینی بازده و بیشترین افتشان چقدر بوده است.

اگر روند بازار نزولی باشد، سهم بخش‌های پرریسک کم و نقد زیاد می‌شود. مبتدی‌ها تعهدی و کوتاه‌مدت نمی‌گیرند. این چارچوب عمومی است، نه تضمین سود.
""")

    with st.expander("🧩 فرق تب‌ها چیست؟ (چرا تعهدی یک‌جاست)"):
        st.markdown("""
- **📊 اسپات:** سیگنال‌های **خرید روزانه و هفتگی** (سوینگ)؛ خرید معمولی بدون اهرم.
- **🧭 استراتژی:** سرمایه‌ات را تقسیم می‌کند و برای هر استراتژی می‌گوید **کدام ارز، در چه قیمتی، با چه مبلغی**.
- **⏱ کوتاه‌مدت (اسپات):** سیگنال‌های **ساعتی و ۴ ساعته** برای خرید معمولی (بدون اهرم و بدون شورت).
- **⚡ تعهدی:** **تنها جای لانگ و شورت با اهرم.** بالای تب انتخاب می‌کنی که «چنددروزه» (کندل روزانه) باشد یا «ساعتی تا یک‌روزه» (کندل ۱ و ۴ ساعته).
  اگر ارزی بالا می‌رود «لانگ» و اگر پایین می‌آید «شورت» پیشنهاد می‌شود؛ اگر سیگنال مطمئن نباشد، «فرصت احتمالی» با ریسک نصف و «نقشه‌ی ارزها» نشان داده می‌شود.
- **📒 معاملات من:** معامله‌هایی که واقعاً باز کردی و پیگیری‌شان.
- **🔎 جزئیات:** دلیل هر عدد برای یک ارز.
""")

    st.markdown("#### 📚 فرهنگ اصطلاحات")
    q = st.text_input("جستجو در اصطلاحات", placeholder="مثلاً RSI، حد ضرر، صبر...", key="gloss_q").strip().lower()
    items = [(t, d) for t, d in GLOSSARY if not q or q in t.lower() or q in d.lower()]
    if items:
        st.markdown("".join(f'<div class="term"><b>{esc(t)}</b><span>{esc(d)}</span></div>' for t, d in items),
                    unsafe_allow_html=True)
    else:
        st.caption("چیزی پیدا نشد.")


with t_guide:
    guide()

"""
دستیار تحلیل بازار — نسخه‌ی موبایل‌محور و کاملاً فارسی (راست‌چین)
اجرا:  streamlit run app.py     (کنار فایل crypto_analyzer.py)
"""
import html
import time
import streamlit as st
import crypto_analyzer as ca

st.set_page_config(page_title="دستیار تحلیل بازار", page_icon="📊", layout="centered",
                   initial_sidebar_state="collapsed")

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
LABEL = {"BUY": ("خرید", "buy"), "SELL": ("فروش / خروج", "sell"), "HOLD": ("صبر", "hold")}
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


def pct(x, sign=True):
    return ltr(fa(f"{x:+.1f}" if sign else f"{x:.1f}") + "٪")


def why(r):
    i = r["info"]
    p = [f"روند {i['trend']}", f"RSI {fa(round(i['rsi']))}", f"MACD {i['macd']}"]
    if r["n"] >= 8:
        p.append(f"بک‌تست: {fa(round(r['win'] * 100))}٪ موفق از {fa(r['n'])} سیگنال")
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
        f'<div class="grid">'
        f'<div><small>قیمت فعلی (تومان)</small><b>{num(r["price"] * usd)}</b></div>'
        f'<div><small>🛑 حد ضرر (تومان)</small><b class="neg">{num(r["stop"] * usd)}</b><em>{pct((r["stop"] / e - 1) * 100)}</em></div>'
        f'<div><small>🎯 هدف (تومان)</small><b class="pos">{num(r["target"] * usd)}</b><em>{pct((r["target"] / e - 1) * 100)}</em></div>'
        f'<div><small>💰 مبلغ ورود (تومان)</small><b>{num(r["value"] * usd)}</b><em>{pct(r["value"] / cap_usd * 100, False)} سرمایه</em></div>'
        f'<div style="grid-column:1/3"><small>⚠️ حداکثر زیان اگه حد ضرر بخوره (تومان)</small>'
        f'<b class="neg">{num(r["loss"] * usd)}</b><em>{pct(r["loss"] / cap_usd * 100, False)} از کل سرمایه</em></div>'
        f'</div><div class="why">{esc(why(r))}</div></div>')


def list_row(r, usd):
    note = f'<small>{esc(r["note"])}</small>' if r["note"] else ""
    return (f'<div class="rowl"><b>{esc(r["asset"])}</b>{pill(r["action"])}'
            f'<span>امتیاز {ltr(fa(round(r["score"])))}</span><span>{num(r["price"] * usd)} تومان</span>{note}</div>')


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
    return (
        f'<div class="card"><div class="top"><span class="name">{esc(r["asset"])}</span>{pill(r["action"])}</div>{note}'
        + kv("روند", "میانگین‌های ۲۰ / ۵۰ / ۲۰۰ روزه", i["trend"])
        + kv("قدرت روند (ADX)", "زیر ۲۰ یعنی روند ضعیف", f'{ltr(fa(round(i["adx"])))} ({adx_t})')
        + kv("RSI", "بالای ۷۰ زیاد بالا رفته، زیر ۳۰ زیاد پایین آمده", f'{ltr(fa(round(i["rsi"])))} ({rsi_t})')
        + kv("MACD", "جهت و شتاب روند", i["macd"])
        + kv("امتیاز روزانه / هفتگی", "از منفی ۱۰۰ تا مثبت ۱۰۰", ltr(fa(round(r["dscore"])) + " / " + fa(round(r["wscore"]))))
        + kv("نظر TradingView", "جمع‌بندی ۲۶ اندیکاتور", "نامشخص" if r["tv"] is None else TVTXT[r["tv"]])
        + kv("بک‌تست", "عملکرد همین سیگنال در گذشته‌ی همین ارز", bt)
        + kv("اخبار مرتبط", "تعداد تیترهای پیداشده", fa(r["news"]))
        + '</div>')
# ==== HTML BUILDERS END ====


def run_analysis(n, custom, use_tv, use_news, gold_on, bar):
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
    rows, total = [], len(coins) + (1 if gold_on else 0)

    def add(sym, a, d, tv, nh):
        rows.append(dict(asset=sym, price=a["price"], action=d["action"], score=d["total"], conf=d["conf"],
                         note=d["note"], entry=d["entry"], stop=d["stop"], target=d["target"],
                         win=a["bt"]["win"], n=a["bt"]["n"], reliable=a["bt"]["reliable"], tv=tv,
                         dscore=a["d"], wscore=a["w"], info=a["info"], news=nh))

    for i, c in enumerate(coins):
        sym = c["symbol"].upper()
        bar.progress(i / total, text=f"در حال تحلیل {sym} ({i + 1} از {total})")
        a = ca.analyze(ca.get_ohlcv(ex, sym))
        if a:
            ns, nh = ca.news_score(news, c["name"], sym)
            tv = ca.tv_reco(sym) if use_tv else None
            add(sym, a, ca.decide(a, ca.fund_score(mk_by.get(sym)), ns, tv, fg_val), tv, nh)
        time.sleep(ex.rateLimit / 1000 if ex else 0.3)
    if gold_on:
        bar.progress(len(coins) / total, text="در حال تحلیل طلا")
        a = ca.analyze(ca.fetch_gold())
        if a:
            tv = ca.tv_reco("XAUUSD", gold=True) if use_tv else None
            add("طلا", a, ca.decide(a, 0, 0, tv, None), tv, 0)
    bar.progress(1.0, text="تمام شد ✅")
    return dict(rows=rows, fg=(fg_val, fg_txt), at=time.strftime("%H:%M  %Y-%m-%d"))


# ------------------------------ سربرگ ------------------------------
st.markdown('<div class="hero"><b>📊 دستیار تحلیل بازار</b>'
            '<span>بگو چقدر سرمایه داری؛ بهت می‌گم کی بخری، کجا حد ضرر بذاری و چقدر وارد بشی.</span>'
            '<div class="tags"><i>🛡 حد ضرر خودکار</i><i>✅ چند فیلتر تایید</i><i>🇮🇷 تومان</i></div></div>',
            unsafe_allow_html=True)

# ------------------------------ تنظیمات ------------------------------
max_share, risk_total, auto, manual_usd = 20, 3.0, True, 98000
count, custom_txt, use_tv, use_news, gold_on = 30, "", True, True, True
with st.expander("⚙️ تنظیمات من", expanded="res" not in st.session_state):
    capital = st.number_input("💰 سرمایه‌ی شما (تومان)", min_value=1_000_000, value=50_000_000, step=5_000_000,
                              help="کل پولی که برای بازار کنار گذاشتی.")
    risk_pct = st.slider("🛑 ریسک هر معامله (٪ از سرمایه)", 0.25, 3.0, 1.0, 0.25,
                         help="اگه حد ضرر بخوره، حداکثر همین درصد از کل سرمایه‌ات از دست میره. ۱٪ رایج و محتاطانه است.")
    if st.checkbox("تنظیمات پیشرفته"):
        max_share = st.slider("سقف هر معامله (٪ از سرمایه)", 5, 50, 20, 5)
        risk_total = st.slider("سقف ریسک کل همه‌ی معاملات (٪)", 1.0, 10.0, 3.0, 0.5)
        auto = st.checkbox("نرخ دلار خودکار از نوبیتکس", value=True)
        manual_usd = st.number_input("نرخ دلار دستی (تومان)", min_value=1000, value=98000, step=500, disabled=auto)
        count = st.slider("تعداد ارز برای تحلیل", 10, 100, 30, 10, help="هرچه بیشتر، کندتر.")
        custom_txt = st.text_input("یا ارزهای دلخواه (با فاصله)", placeholder="BTC ETH SOL")
        use_tv = st.checkbox("تایید دوم از TradingView", value=True)
        use_news = st.checkbox("بررسی اخبار", value=True)
        gold_on = st.checkbox("طلا هم تحلیل شود", value=True)

go = st.button("🔍 شروع تحلیل", type="primary", use_container_width=True)
if go:
    bar = st.progress(0.0, text="شروع... (حدود ۱ تا ۳ دقیقه)")
    st.session_state["res"] = run_analysis(count, custom_txt.upper().split(), use_tv, use_news, gold_on, bar)
    st.session_state["usd"] = ca.usd_rate_toman(None if auto else manual_usd)
    bar.empty()

tab1, tab2, tab3 = st.tabs(["📊 نتیجه", "🔎 جزئیات", "📖 راهنما"])
res = st.session_state.get("res")
usd, usd_src = st.session_state.get("usd", (None, ""))

with tab1:
    if not res:
        st.markdown(
            '<div class="card"><b>شروع سریع</b>'
            '<div class="step"><i>۱</i><span>در «تنظیمات من» سرمایه و ریسک مورد نظرت را وارد کن.</span></div>'
            '<div class="step"><i>۲</i><span>دکمه‌ی «شروع تحلیل» را بزن و چند دقیقه صبر کن.</span></div>'
            '<div class="step"><i>۳</i><span>اگر سیگنال خرید بود، حد ضرر و مبلغ ورود را همان‌جا می‌بینی.</span></div></div>',
            unsafe_allow_html=True)
    elif not res["rows"]:
        st.markdown('<div class="note">هیچ داده‌ای دریافت نشد. ممکن است صرافی‌ها از این سرور در دسترس نباشند. '
                    'چند دقیقه بعد دوباره امتحان کن یا ارزهای دلخواه (مثل BTC ETH) را در تنظیمات پیشرفته بده.</div>',
                    unsafe_allow_html=True)
    elif not usd:
        st.markdown('<div class="note">💵 نرخ دلار خودکار گرفته نشد. برنامه برای تبدیل سرمایه‌ی تومانی تو به دلار و حساب کردن '
                    'مبلغ ورود و حد ضرر، به این عدد نیاز دارد (دلیلش در تب «راهنما» توضیح داده شده). '
                    'نرخ امروز تتر/دلار را وارد کن:</div>', unsafe_allow_html=True)
        v = st.number_input("نرخ دلار امروز (تومان)", min_value=1000, value=98000, step=500, key="usd_in")
        if st.button("✅ ثبت نرخ", key="usd_btn", use_container_width=True):
            st.session_state["usd"] = (float(v), "دستی")
            st.rerun()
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

        if not buys:
            st.markdown('<div class="note">🕒 الان هیچ سیگنال خرید مطمئنی نیست. صبر کردن هم یک تصمیم درست است؛ '
                        'ابزار عمداً سخت‌گیر است و فقط وقتی همه‌ی فیلترها هم‌زمان تایید کنند «خرید» می‌دهد.</div>',
                        unsafe_allow_html=True)
        else:
            st.markdown("#### 🟢 سیگنال‌های خرید")
            st.markdown("".join(buy_card(r, usd, cap_usd) for r in buys), unsafe_allow_html=True)
            st.markdown('<div class="tip">📌 برای ثبت سفارش قدم‌به‌قدم، تب «راهنما ← چطور سفارش بدهم؟» را بخوان. '
                        'حد ضرر را همان لحظه‌ی خرید ثبت کن.</div>', unsafe_allow_html=True)
            tot_pct = fa(f"{sum(r['loss'] for r in buys) / cap_usd * 100:.2f}")
            st.caption(f"مجموع ریسک همه‌ی خریدها: {tot_pct}٪ سرمایه "
                       f"(سقف تو: {fa(risk_total)}٪). حد ضرر را همان لحظه‌ی خرید در صرافی ثبت کن.")

        with st.expander(f"⚪ صبر ({fa(len(holds))})"):
            st.markdown("".join(list_row(r, usd) for r in holds) or "—", unsafe_allow_html=True)
        with st.expander(f"🔴 فروش / خروج ({fa(len(sells))})"):
            st.caption("اگه این ارزها را داری، شرایط تکنیکالشان ضعیف است؛ خروج یا کم کردن حجم را بررسی کن.")
            st.markdown("".join(list_row(r, usd) for r in sells) or "—", unsafe_allow_html=True)

with tab2:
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
    ("مبلغ ورود", "پولی که پیشنهاد می‌شود وارد این ارز کنی؛ طوری حساب شده که اگر حد ضرر بخورد فقط درصد انتخابی‌ات از کل سرمایه را از دست بدهی."),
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
**🟢 خرید:** همه‌ی این‌ها هم‌زمان برقرارند: امتیاز بالا، بک‌تست همان ارز قابل اعتماد، روزانه و هفتگی هم‌جهت،
تایید TradingView و نبودن طمع شدید در بازار. فقط اینجا کارت حد ضرر و مبلغ ورود نشان داده می‌شود.

**⚪ صبر:** یعنی «الان وقت ورود نیست»، نه «بفروش». سه دلیل رایج دارد:
- امتیاز کافی نیست و بازار جهت مشخصی ندارد.
- امتیاز خوب است ولی یک فیلتر تایید نکرده. دلیلش در لیست «صبر» زیر اسم ارز نوشته می‌شود
  (مثلاً «بک‌تست قابل اعتماد نیست» یا «بازار در طمع شدید است»).
- بازار در حالت خنثی است.

اگر ارز را نداری: وارد نشو. اگر داری: با حد ضرر و هدف خودت نگهش دار.

**🔴 فروش / خروج:** شرایط تکنیکال ضعیف است. اگر ارز را داری، به خروج یا کم کردن حجم فکر کن.
این ابزار پیشنهاد «شورت» (سود از ریزش) نمی‌دهد.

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
3. مقدار = «مبلغ ورود» ÷ قیمت. مثال: مبلغ ۱۵ میلیون تومان و قیمت هر واحد ۳۰۰ هزار تومان ⇒ ۵۰ واحد.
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

    st.markdown("#### 📚 فرهنگ اصطلاحات")
    q = st.text_input("جستجو در اصطلاحات", placeholder="مثلاً RSI، حد ضرر، صبر...", key="gloss_q").strip().lower()
    items = [(t, d) for t, d in GLOSSARY if not q or q in t.lower() or q in d.lower()]
    if items:
        st.markdown("".join(f'<div class="term"><b>{esc(t)}</b><span>{esc(d)}</span></div>' for t, d in items),
                    unsafe_allow_html=True)
    else:
        st.caption("چیزی پیدا نشد.")


with tab3:
    guide()

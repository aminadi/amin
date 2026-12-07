"""
محیط کاربری دستیار تحلیل بازار
نصب:  pip install streamlit ccxt pandas numpy requests yfinance feedparser tradingview-ta
اجرا: streamlit run app.py        (فایل crypto_analyzer.py باید کنار همین فایل باشد)
"""
import time
import pandas as pd
import streamlit as st
import crypto_analyzer as ca

st.set_page_config(page_title="دستیار تحلیل بازار", page_icon="📊", layout="wide")

st.markdown("""
<style>
html, body, [class*="css"], .stMarkdown, .stMetric, label { direction: rtl; text-align: right;
  font-family: Vazirmatn, Tahoma, "Segoe UI", sans-serif; }
section[data-testid="stSidebar"] { direction: rtl; }
.big { font-size: 1.9rem; font-weight: 800; margin-bottom: 0; }
.sub { color: #6b7280; margin-top: 0; }
.pill { display:inline-block; padding: 2px 12px; border-radius: 999px; font-weight:700; font-size: .9rem; }
.buy  { background:#dcfce7; color:#166534; }
.sell { background:#fee2e2; color:#991b1b; }
.hold { background:#f3f4f6; color:#374151; }
.box  { background:#fef9c3; border-radius:10px; padding:10px 14px; color:#713f12; }
</style>
""", unsafe_allow_html=True)

LABEL = {"BUY": ("خرید", "buy", "🟢"), "SELL": ("فروش / خروج", "sell", "🔴"), "HOLD": ("صبر", "hold", "⚪")}


def fmt(x):
    return "—" if x is None or pd.isna(x) else f"{x:,.0f}"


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
            add("طلا (XAU/USD)", a, ca.decide(a, 0, 0, tv, None), tv, 0)
    bar.progress(1.0, text="تمام شد ✅")
    return dict(rows=rows, fg=(fg_val, fg_txt), at=time.strftime("%H:%M  %Y-%m-%d"))


# ------------------------------ نوار کناری ------------------------------
st.sidebar.header("⚙️ تنظیمات شما")
capital = st.sidebar.number_input("سرمایه‌ی شما (تومان)", min_value=1_000_000, value=50_000_000, step=5_000_000,
                                  help="کل پولی که برای بازار کنار گذاشتی.")
risk_pct = st.sidebar.slider("ریسک هر معامله (٪ از سرمایه)", 0.25, 3.0, 1.0, 0.25,
                             help="اگه حد ضرر بخوره، حداکثر همین درصد از کل سرمایه‌ات از دست میره. ۱٪ توصیه‌ی رایج است.")
max_share = st.sidebar.slider("سقف هر معامله (٪ از سرمایه)", 5, 50, 20, 5,
                              help="حتی اگه حد ضرر خیلی نزدیک باشه، بیشتر از این درصد روی یک ارز نمی‌رود.")
risk_total = st.sidebar.slider("سقف ریسک کل همه معاملات (٪)", 1.0, 10.0, 3.0, 0.5,
                               help="مجموع ضرر احتمالی همه‌ی سیگنال‌ها اگه همزمان حد ضرر بخورند. اگه بیشتر شد، مبلغ‌ها کم می‌شوند.")
st.sidebar.divider()
auto = st.sidebar.checkbox("نرخ دلار از نوبیتکس خودکار گرفته شود", value=True)
manual_usd = st.sidebar.number_input("نرخ دلار دستی (تومان)", min_value=1000, value=98000, step=500, disabled=auto)
count = st.sidebar.slider("تعداد ارز برای تحلیل", 10, 100, 30, 10, help="هرچه بیشتر، کندتر.")
custom_txt = st.sidebar.text_input("یا ارزهای دلخواه (با فاصله)", placeholder="BTC ETH SOL")
use_tv = st.sidebar.checkbox("تایید دوم از TradingView (نیاز به VPN)", value=True)
use_news = st.sidebar.checkbox("بررسی اخبار (نیاز به VPN)", value=True)
gold_on = st.sidebar.checkbox("طلا هم تحلیل شود", value=True)
go = st.sidebar.button("🔍 شروع تحلیل", type="primary", use_container_width=True)

# ------------------------------ بالای صفحه ------------------------------
st.markdown('<p class="big">📊 دستیار تحلیل بازار</p>', unsafe_allow_html=True)
st.markdown('<p class="sub">تحلیل تکنیکال + بک‌تست + تایید TradingView + مدیریت ریسک، در یک نگاه</p>',
            unsafe_allow_html=True)

if go:
    bar = st.progress(0.0, text="شروع...")
    st.session_state["res"] = run_analysis(count, custom_txt.upper().split(), use_tv, use_news, gold_on, bar)
    st.session_state["usd"] = ca.usd_rate_toman(None if auto else manual_usd)

tab1, tab2, tab3 = st.tabs(["✅ نتیجه", "🔎 جزئیات هر دارایی", "📖 راهنما"])
res = st.session_state.get("res")
usd, usd_src = st.session_state.get("usd", (None, ""))

with tab1:
    if not res:
        st.info("از نوار کناری سرمایه و ریسک را تنظیم کن و «شروع تحلیل» را بزن. (VPN روشن باشد.)")
    elif not usd:
        st.error("نرخ دلار گرفته نشد. در نوار کناری تیک خودکار را بردار و نرخ را دستی وارد کن، بعد دوباره تحلیل کن.")
    else:
        rows = res["rows"]
        cap_usd = capital / usd
        fg_val, fg_txt = res["fg"]
        buys = [r for r in rows if r["action"] == "BUY"]
        sells = [r for r in rows if r["action"] == "SELL"]
        holds = [r for r in rows if r["action"] == "HOLD"]

        # اندازه‌ی معامله و سقف ریسک کل
        for r in buys:
            r["qty"], r["value"], r["loss"] = ca.position(cap_usd, risk_pct, r["entry"], r["stop"], max_share / 100)
        tot_loss = sum(r["loss"] for r in buys)
        cap_loss = cap_usd * risk_total / 100
        scale = min(1.0, cap_loss / tot_loss) if tot_loss else 1.0
        for r in buys:
            for k in ("qty", "value", "loss"):
                r[k] *= scale

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("🟢 خرید", len(buys))
        c2.metric("⚪ صبر", len(holds))
        c3.metric("🔴 فروش / خروج", len(sells))
        c4.metric("ترس و طمع بازار", f"{fg_val}" if fg_val is not None else "—", fg_txt or None)
        st.caption(f"آخرین تحلیل: {res['at']}  |  نرخ دلار: {usd:,.0f} تومان ({usd_src})")

        st.subheader("🟢 سیگنال‌های خرید")
        if not buys:
            st.markdown('<div class="box">الان هیچ سیگنال مطمئنی نیست. صبر کردن هم یک تصمیم درست است؛ '
                        'ابزار عمداً سخت‌گیر است و فقط وقتی همه‌ی فیلترها تایید کنند «خرید» می‌دهد.</div>',
                        unsafe_allow_html=True)
        for r in sorted(buys, key=lambda x: -x["conf"]):
            with st.container(border=True):
                a, b, c = st.columns([1.2, 2, 2])
                a.markdown(f"### {r['asset']}")
                a.markdown('<span class="pill buy">خرید</span>', unsafe_allow_html=True)
                a.progress(min(100, int(r["conf"])) / 100, text=f"اطمینان {r['conf']}٪")
                b.metric("قیمت فعلی (تومان)", fmt(r["price"] * usd))
                b.metric("حد ضرر (تومان)", fmt(r["stop"] * usd),
                         f"{(r['stop'] / r['entry'] - 1) * 100:.1f}٪", delta_color="inverse")
                b.metric("هدف (تومان)", fmt(r["target"] * usd), f"{(r['target'] / r['entry'] - 1) * 100:+.1f}٪")
                c.metric("مبلغ پیشنهادی برای ورود (تومان)", fmt(r["value"] * usd),
                         f"{r['value'] / cap_usd * 100:.1f}٪ از سرمایه", delta_color="off")
                c.metric("حداکثر زیان اگه حد ضرر بخوره (تومان)", fmt(r["loss"] * usd),
                         f"{r['loss'] / cap_usd * 100:.2f}٪ از سرمایه", delta_color="off")
        if buys:
            st.caption(f"مجموع ریسک همه‌ی خریدها: {sum(r['loss'] for r in buys) / cap_usd * 100:.2f}٪ سرمایه "
                       f"(سقف تو: {risk_total}٪).  حد ضرر را حتماً در صرافی ثبت کن، نه فقط در ذهن.")

        def table(lst):
            return pd.DataFrame([{
                "دارایی": r["asset"], "تصمیم": LABEL[r["action"]][2] + " " + LABEL[r["action"]][0],
                "امتیاز": round(r["score"]), "قیمت (تومان)": fmt(r["price"] * usd),
                "توضیح": r["note"] or ""} for r in lst])

        with st.expander(f"⚪ صبر ({len(holds)})"):
            if holds:
                st.dataframe(table(sorted(holds, key=lambda x: -x["score"])), hide_index=True,
                             use_container_width=True)
        with st.expander(f"🔴 فروش / خروج ({len(sells)})"):
            st.caption("اگه این ارزها را داری، شرایط تکنیکال ضعیف است؛ خروج یا کم کردن حجم را بررسی کن.")
            if sells:
                st.dataframe(table(sorted(sells, key=lambda x: x["score"])), hide_index=True,
                             use_container_width=True)

with tab2:
    if not res:
        st.info("اول تحلیل را اجرا کن.")
    else:
        names = [r["asset"] for r in res["rows"]]
        pick = st.selectbox("دارایی را انتخاب کن", names)
        r = next(x for x in res["rows"] if x["asset"] == pick)
        lab = LABEL[r["action"]]
        st.markdown(f"## {pick}  <span class='pill {lab[1]}'>{lab[0]}</span>", unsafe_allow_html=True)
        if r["note"]:
            st.markdown(f"<div class='box'>⚠️ {r['note']}</div>", unsafe_allow_html=True)
        i = r["info"]
        st.markdown(f"""
- **روند (میانگین‌های ۲۰/۵۰/۲۰۰ روزه):** {i['trend']}
- **قدرت روند (ADX):** {i['adx']:.0f}  ({'قوی' if i['adx'] >= 25 else 'ضعیف'})
- **RSI:** {i['rsi']:.0f}  ({'اشباع خرید' if i['rsi'] > 70 else 'اشباع فروش' if i['rsi'] < 30 else 'عادی'})
- **MACD:** {i['macd']}
- **امتیاز روزانه / هفتگی:** {r['dscore']:.0f} / {r['wscore']:.0f}
- **نظر TradingView:** {'نامشخص' if r['tv'] is None else {1: 'خرید قوی', 0.5: 'خرید', 0: 'خنثی', -0.5: 'فروش', -1: 'فروش قوی'}[r['tv']]}
- **اخبار مرتبط پیدا شده:** {r['news']} مورد
""")
        if r["n"] >= 8:
            st.markdown(f"**بک‌تست:** در گذشته‌ی همین ارز، {r['n']} بار سیگنال خرید آمده و {r['win'] * 100:.0f}٪ آن‌ها "
                        f"بعد از ۱۰ روز سودده بوده. {'✅ قابل اعتماد' if r['reliable'] else '❌ قابل اعتماد نیست'}")
        else:
            st.markdown("**بک‌تست:** سابقه‌ی کافی برای قضاوت وجود ندارد.")

with tab3:
    st.markdown("""
### این ابزار چه می‌کند؟
قیمت‌ها را از نوبیتکس می‌گیرد، هفت اندیکاتور تکنیکال را روی نمودار **روزانه و هفتگی** حساب می‌کند،
سابقه‌ی همین سیگنال را روی همان ارز **بک‌تست** می‌کند، با نظر **TradingView** و شاخص **ترس و طمع** تطبیق می‌دهد،
و در نهایت «خرید / صبر / فروش» با **حد ضرر و مبلغ ورود متناسب با سرمایه‌ات** می‌دهد.

### چرا «خرید» کم صادر می‌شود؟
برای کم کردن خطا، خرید فقط وقتی داده می‌شود که **همه‌ی این‌ها** هم‌زمان درست باشند:
امتیاز کل بالا · بک‌تست همان ارز قابل اعتماد · روزانه و هفتگی هم‌جهت · TradingView تایید کند · بازار در طمع شدید نباشد.
بیشتر روزها نتیجه «صبر» است و این عمداً است.

### حد ضرر و مبلغ ورود چطور حساب می‌شود؟
- حد ضرر = ۲ برابر ATR (میانگین نوسان روزانه) زیر قیمت ورود؛ هدف = ۳ برابر ATR بالاتر.
- مبلغ ورود طوری است که **اگر حد ضرر بخورد، فقط «ریسک هر معامله» درصد از کل سرمایه** از دست برود.
- دو سقف دیگر هم هست: سقف هر معامله و سقف ریسک کل. اگر سیگنال‌ها زیاد باشند، مبلغ‌ها خودکار کم می‌شوند.

### اصطلاحات
- **RSI:** بالای ۷۰ یعنی احتمالاً زیاد بالا رفته؛ زیر ۳۰ یعنی زیاد پایین آمده.
- **MACD / میانگین‌های متحرک:** جهت و شتاب روند.
- **ADX:** قدرت روند؛ زیر ۲۰ یعنی روند ضعیف و سیگنال کم‌اعتبارتر.
- **ATR:** میزان نوسان معمول روزانه.
- **اطمینان:** ترکیبی از نتیجه‌ی بک‌تست، هم‌جهتی تایم‌فریم‌ها و تایید TradingView.

### قوانین طلایی
1. حد ضرر را همان لحظه‌ی خرید در صرافی ثبت کن.
2. هیچ‌وقت حد ضرر را عقب‌تر نبر.
3. فقط پولی را وارد کن که تحمل از دست دادنش را داری.
4. «صبر» هم یک موقعیت معاملاتی است.

### محدودیت‌ها (صادقانه)
- هیچ ابزاری آینده را پیش‌بینی نمی‌کند و بک‌تست گذشته، سود آینده را تضمین نمی‌کند. ریسک صفر وجود ندارد.
- حد ضرر نزدیک‌تر یعنی ضرر هر معامله کمتر، اما دفعات بیشتری فعال می‌شود.
- اخبار و فاندامنتال فقط به‌صورت ساده سنجیده می‌شوند. اخبار ناگهانی (هک، قانون جدید) را هیچ اندیکاتوری نمی‌بیند.
- در شرایط حاد (قطع اینترنت، توقف صرافی) ممکن است حد ضرر در قیمت دلخواه اجرا نشود.
- «سیگنال‌های کانال‌های تلگرامی» عمداً استفاده نشده؛ منبع‌شان قابل راستی‌آزمایی نیست و بسیاری از آن‌ها پامپ و کلاه‌برداری‌اند.
- این ابزار مشاور مالی نیست؛ تصمیم و مسئولیت نهایی با خودت است.
""")

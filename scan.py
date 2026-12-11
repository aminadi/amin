"""
اسکنر اعلان: روی GitHub Actions هر ساعت اجرا می‌شود و فقط وقتی سیگنال تازه بود پیام می‌فرستد.
متغیرهای محیطی (Secrets): TELEGRAM_TOKEN/TELEGRAM_CHAT_ID یا BALE_TOKEN/BALE_CHAT_ID یا NTFY_TOPIC،
CAPITAL_TOMAN، USD_RATE، RISK_PCT (۱)، FEE_PCT (۰٫۵)، MAX_LEV (۳)، MODE (margin|spot)، TF (1h|4h)، COINS، COOLDOWN_H (۶)،
CRYPTOQUANT_KEY (اختیاری)، EXTRA_MARGIN، EXTRA_EVENTS
"""
import json
import os
import time

import requests

import crypto_analyzer as ca


def env(k, d=""):
    return os.getenv(k) or d


COINS = env("COINS", "BTC ETH SOL XRP DOGE ADA SHIB CHZ ZEC XAUT API3 MAGIC RNDR DYDX LDO").upper().split()
TF = env("TF", "1h")
MODE = env("MODE", "margin")
CAPITAL = float(env("CAPITAL_TOMAN", "0"))
USD = float(env("USD_RATE", "0"))
RISK = float(env("RISK_PCT", "1"))
FEE = float(env("FEE_PCT", "0.5")) / 100
LEV = int(float(env("MAX_LEV", "3")))
COOLDOWN = float(env("COOLDOWN_H", "6")) * 3600
ALLOWED = ca.MARGIN_COINS | set(env("EXTRA_MARGIN").upper().split())
STATE = "scan_state.json"


def n(x):
    return f"{x:,.0f}" if abs(x) >= 1000 else (f"{x:,.2f}" if abs(x) >= 1 else f"{x:.5f}")


def money(x):
    return f"{n(x * USD)} تومان" if USD else f"{n(x)} $"


def send(text):
    ok = False
    try:
        if env("TELEGRAM_TOKEN") and env("TELEGRAM_CHAT_ID"):
            r = requests.post(f"https://api.telegram.org/bot{env('TELEGRAM_TOKEN')}/sendMessage", timeout=20,
                              data={"chat_id": env("TELEGRAM_CHAT_ID"), "text": text})
            ok = ok or r.ok
        if env("BALE_TOKEN") and env("BALE_CHAT_ID"):
            r = requests.post(f"https://tapi.bale.ai/bot{env('BALE_TOKEN')}/sendMessage", timeout=20,
                              json={"chat_id": env("BALE_CHAT_ID"), "text": text})
            ok = ok or r.ok
        if env("NTFY_TOPIC"):
            r = requests.post(f"https://ntfy.sh/{env('NTFY_TOPIC')}", timeout=20, data=text.encode("utf-8"),
                              headers={"Title": "Trade signal", "Priority": "high"})
            ok = ok or r.ok
    except Exception as e:
        print("send error:", e)
    print(text, "\n---", "sent" if ok else "NOT sent")
    return ok


def load_state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return {}


def build_message(sym, side, sg, a):
    word = {"long": "خرید / لانگ", "short": "شورت"}[side]
    soft = bool(sg.get("warns") is not None and sg.get("soft"))
    risk = RISK / 2 if soft else RISK
    head = f"💡 فرصت احتمالی (تایید ناقص: {'؛ '.join(sg.get('warns', []))}) — {word} — {sym}" if soft else f"🔔 سیگنال {word} — {sym}"
    lines = [head, f"بازه: {TF} | اطمینان: {sg['conf']}٪" + (" | حجم نصف" if soft else ""),
             f"ورود: {money(sg['entry'])}", f"🛑 حد ضرر: {money(sg['stop'])}", f"🎯 هدف: {money(sg['target'])}",
             f"سود خالص احتمالی (بعد از کارمزد): {sg['net'] * 100:.2f}٪"]
    if CAPITAL and USD:
        cap = CAPITAL / USD
        if MODE == "margin":
            pl = ca.margin_plan(cap, risk, sg["entry"], sg["stop"], side, LEV, 0.20)
            if pl:
                lines += [f"اهرم پیشنهادی: {pl['lev']}×", f"مارجین: {money(pl['margin'])}",
                          f"ارزش پوزیشن: {money(pl['notional'])} (≈ {n(pl['qty'])} واحد {sym})",
                          f"☠️ لیکوئید تقریبی: {money(pl['liq'])}", f"⚠️ حداکثر زیان: {money(pl['loss'])}"]
        else:
            q, v, l = ca.position(cap, risk, sg["entry"], sg["stop"], 0.20)
            lines += [f"مبلغ ورود: {money(v)} (≈ {n(q)} واحد {sym})", f"⚠️ حداکثر زیان: {money(l)}"]
    else:
        lines.append("برای مبلغ ورود، CAPITAL_TOMAN و USD_RATE را در Secrets بگذار.")
    lines += ["⏰ سیگنال ساعتی است؛ تا آخر همان روز ببند.", "حد ضرر را همان لحظه ثبت کن. این پیام توصیه‌ی مالی نیست."]
    return "\n".join(lines)


def main():
    state, now = load_state(), time.time()
    ex = ca.get_exchange()
    fg, _ = ca.fear_greed()
    blk = ca.event_block()
    onc = ca.cq_onchain(env("CRYPTOQUANT_KEY")) if env("CRYPTOQUANT_KEY") else {}
    ok_count, sent = 0, 0
    for sym in COINS:
        try:
            if MODE == "margin" and sym not in ALLOWED:
                continue
            a = ca.analyze_tf(ca.get_ohlcv(ex, sym, TF), TF, FEE)
            if not a:
                continue
            ok_count += 1
            tv = ca.tv_reco(sym, tf=TF)
            cx = dict(event=blk, funding=ca.funding_rate(sym), onchain_z=onc.get(sym))
            d = ca.decide_intraday(a, tv, fg, FEE, cx)
            soft_d = ca.relaxed_intraday(a, tv, fg, FEE, cx) if env("ALERT_SOFT") == "1" else {}
            for side in ("long", "short"):
                if side == "short" and MODE != "margin":
                    continue
                sg = d[side]
                is_soft = False
                if sg["action"] == "HOLD":
                    if side in soft_d:
                        sg, is_soft = dict(soft_d[side], soft=True), True
                    else:
                        continue
                key = f"{sym}:{side}:{TF}" + (":soft" if is_soft else "")
                if now - state.get(key, 0) < COOLDOWN:
                    continue
                if send(build_message(sym, side, sg, a)):
                    state[key] = now
                    sent += 1
        except Exception as e:
            print(sym, "error:", e)
        time.sleep(0.5)
    if ok_count == 0 and now - state.get("_error", 0) > 12 * 3600:
        if send("⚠️ اسکنر نتوانست داده‌ی بازار بگیرد (احتمالاً صرافی‌ها از این سرور در دسترس نیستند). لاگ Actions را ببین."):
            state["_error"] = now
    if env("FIRST_RUN_PING") and "_ping" not in state:
        if send("✅ اسکنر فعال شد. از این به بعد فقط وقتی سیگنال تازه باشد پیام می‌فرستم."):
            state["_ping"] = now
    state = {k: v for k, v in state.items() if now - v < 3 * 86400}
    json.dump(state, open(STATE, "w", encoding="utf-8"))
    print(f"coins ok: {ok_count}, sent: {sent}")


if __name__ == "__main__":
    main()

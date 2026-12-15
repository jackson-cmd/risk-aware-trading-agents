"""Put today's market regime, and what a risk-aware account holds, at the top of the website's home page.

The Website workflow runs this after every US close. It loads the same macro data as ``riskaware regime``,
backtests the built-in risk-aware strategy over the past year so that the run ends at the last close, and writes

* ``site/market.json``: the numbers, for anyone who wants them;
* the block between ``<!-- market:today -->`` and ``<!-- /market:today -->`` in site/index.html (English and
  Chinese) and site/zh/index.html (Chinese).

``--from-json FILE_OR_URL`` only renders a saved market.json: the workflow falls back to the one on the live
site when Yahoo Finance does not answer, so the page shows the last good day (with its date) instead of nothing.

    python scripts/build_market_snapshot.py
    python scripts/build_market_snapshot.py --from-json https://jackson-cmd.github.io/risk-aware-trading-agents/market.json
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PAGES = {SITE / "index.html": ("en", "zh"), SITE / "zh" / "index.html": ("zh",)}
CODES = {"RISK_ON": 0, "NEUTRAL": 1, "UNCERTAIN": 2, "RISK_OFF": 3}
NAMES = ["RISK_ON", "NEUTRAL", "UNCERTAIN", "RISK_OFF"]

# What the risk manager does in each regime (docs/DESIGN.md, section 3), in the words of the home page.
REGIME = {
    "RISK_ON": {
        "en": ("Risk-on", "Follow the trend.",
               "In this regime the risk-aware agent buys pullbacks, breakouts and dips at full size, takes profit "
               "into strength and keeps at least 30% in cash and T-bills."),
        "zh": ("偏多", "顺势而为。",
               "这种状态下，风险感知智能体按正常仓位买回调、突破和下跌，冲高时止盈，现金加短期国债始终不低于 30%。"),
    },
    "NEUTRAL": {
        "en": ("Neutral", "Buy pullbacks, trim into strength.",
               "In this regime the risk-aware agent buys pullbacks to its moving averages and quality dips at 75% of "
               "its normal size, takes profit into strength and keeps at least 30% in cash and T-bills."),
        "zh": ("中性", "回调买入，冲高减仓。",
               "这种状态下，风险感知智能体只在回踩均线和优质股下跌时买，仓位是平时的 75%，冲高时止盈，现金加短期国债不低于 30%。"),
    },
    "UNCERTAIN": {
        "en": ("Uncertain", "Hold, and buy only at strong support.",
               "In this regime the risk-aware agent sells nothing except emergency exits, buys only at the 100- and "
               "200-day averages at half its normal size, and keeps at least 30% in cash and T-bills."),
        "zh": ("不确定", "持有观望，只在强支撑买。",
               "这种状态下，风险感知智能体除紧急止损外一律不卖，只在 100 日和 200 日均线附近买，仓位减半，现金加短期国债不低于 30%。"),
    },
    "RISK_OFF": {
        "en": ("Risk-off", "Hold what you own, and buy only quality dips.",
               "In this regime the risk-aware agent sells nothing except emergency exits, buys only quality dips and "
               "broad ETFs at 35% of its normal size, and keeps at least 30% in cash and T-bills."),
        "zh": ("避险", "持有不卖，只抄优质股。",
               "这种状态下，风险感知智能体除紧急止损外一律不卖，只抄财报过关的优质股和宽基 ETF，仓位是平时的 35%，现金加短期国债不低于 30%。"),
    },
}
WEEKDAYS = {"en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "zh": ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]}
EVENTS = {"FOMC": ("FOMC rate decision", "美联储利率决议"), "CPI": ("CPI inflation", "CPI 通胀数据"),
          "NFP": ("Jobs report", "非农就业报告"), "PPI": ("PPI producer prices", "PPI 生产者物价"),
          "PCE": ("PCE inflation", "PCE 通胀"), "GDP": ("GDP release", "GDP 数据"),
          "OPEX": ("Quarterly options expiry", "季度期权到期日")}


def _num(x) -> float | None:
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(x) or math.isinf(x) else x


def collect(today: date | None = None, prices=None) -> dict:
    """Today's regime and readings, the regime history, the next events and the risk-aware account."""
    import pandas as pd

    from riskaware.backtest.engine import Backtester
    from riskaware.config import AppConfig
    from riskaware.engine import MarketData
    from riskaware.strategy import load_strategy

    today = today or date.today()
    c = AppConfig()
    md = MarketData(c, prices=prices)
    m = md.load([], end=today)
    macro = md.macro.dropna(subset=["spy"])
    regimes = [getattr(r, "value", str(r)) for r in macro["regime"]]
    days = [d.date() for d in macro.index]

    # how long the current regime has lasted, and the one before it
    i = len(regimes) - 1
    while i > 0 and regimes[i - 1] == regimes[-1]:
        i -= 1
    since, run = days[i], len(regimes) - i
    j = i - 1
    while j > 0 and regimes[j - 1] == regimes[i - 1]:
        j -= 1
    before = {"regime": regimes[i - 1], "days": i - j} if i > 0 else None

    last = macro.iloc[-1]
    spy_vs_200 = _num(last["spy"] / last["spy_ema200"] - 1) if _num(last.get("spy_ema200")) else None
    from riskaware.universe import SECTOR_ETFS

    # breadth is the share of the sector ETFs that loaded with enough history: say how many that was
    sectors = sum(1 for etf in SECTOR_ETFS if etf in md.frames and md.frames[etf]["close"].notna().sum() > 220)
    readings = {
        "sectors": sectors,
        "vix": _num(m.vix), "vix_ratio": _num(m.vix_ratio), "fear_greed": _num(m.fear_greed),
        "cnn_fear_greed": _num(m.cnn_fear_greed), "breadth": _num(m.breadth), "spy_trend": m.spy_trend,
        "spy_vs_ema200": spy_vs_200, "credit_z": _num(m.credit_z), "risk_score": _num(m.risk_score),
    }
    events = [{"day": e.day.isoformat(), "kind": e.kind, "time": e.time, "estimated": bool(e.estimated)}
              for e in md.calendar.upcoming(m.day, 35)][:5]

    # the built-in strategy over the past year, ending at the last close
    start = m.day - timedelta(days=365)
    res = Backtester(c, md.prices).run(load_strategy("risk_aware", {}), start, m.day, initial_cash=100_000)
    eq, spy = res.equity, res.benchmark
    held = {s: q for s, q in res.final_holdings.items() if q}
    closes = md.prices.history(list(held), start, m.day + timedelta(days=1)) if held else {}
    value = {s: q * float(closes[s]["close"].dropna().iloc[-1]) for s, q in held.items() if s in closes}
    equity = float(eq.iloc[-1])
    treasury, tbill = c.universe.treasury_symbol, c.universe.cash_vehicle or "SGOV"
    stocks = sum(v for s, v in value.items() if s not in (treasury, tbill)) / equity
    treas = value.get(treasury, 0.0) / equity
    trades = res.trades
    recent = trades[pd.to_datetime(trades["date"]).dt.date >= since] if len(trades) else trades
    n3 = min(63, len(eq) - 1)
    account = {
        "start": eq.index[0].date().isoformat(), "end": eq.index[-1].date().isoformat(),
        "universe": c.universe.preset, "symbols": len(c.universe.resolve()), "profile": c.risk_profile().name,
        "cash": max(0.0, 1 - stocks - treas), "stocks": stocks, "treasuries": treas,
        "positions": sum(1 for s in value if s not in (treasury, tbill)),
        "return_3m": float(eq.iloc[-1] / eq.iloc[-1 - n3] - 1), "spy_3m": float(spy.iloc[-1] / spy.iloc[-1 - n3] - 1),
        "return_12m": float(eq.iloc[-1] / eq.iloc[0] - 1), "spy_12m": float(spy.iloc[-1] / spy.iloc[0] - 1),
        "buys_since": int((recent["side"] == "BUY").sum()) if len(recent) else 0,
        "sells_since": int((recent["side"] == "SELL").sum()) if len(recent) else 0,
    }
    tail = 252
    history = [[d.isoformat(), CODES.get(r, 1), round(float(s), 2)]
               for d, r, s in zip(days[-tail:], regimes[-tail:], macro["spy"].iloc[-tail:], strict=True)]
    return {
        "as_of": m.day.isoformat(), "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "regime": regimes[-1], "since": since.isoformat(), "days": run, "before": before,
        "readings": readings, "events": events, "account": account, "history": history,
    }


# --- rendering --------------------------------------------------------------------------------------------------

def _day(iso: str, lang: str, weekday: bool = True) -> str:
    d = date.fromisoformat(iso)
    if lang == "zh":
        return f"{d.year} 年 {d.month} 月 {d.day} 日" + (f"（{WEEKDAYS['zh'][d.weekday()]}）" if weekday else "")
    text = f"{d:%B} {d.day}, {d.year}"
    return f"{WEEKDAYS['en'][d.weekday()]}, {text}" if weekday else text


def _short(iso: str, lang: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.month} 月 {d.day} 日" if lang == "zh" else f"{d:%b} {d.day}"


def _pct(x: float | None, signed: bool = False) -> str:
    if x is None:
        return "–"
    return f"{x:+.1%}" if signed else f"{x:.0%}"


def _readings(r: dict, lang: str) -> list[tuple[str, str, str]]:
    zh = lang == "zh"
    rows = []
    vix = r.get("vix")
    if vix is not None:
        level = ("calm", "平静") if vix < 15 else ("normal", "正常") if vix < 20 else \
            ("elevated", "偏高") if vix < 30 else ("high", "很高")
        rows.append(("VIX（恐慌指数）" if zh else "VIX (fear index)", f"{vix:.1f}", level[zh]))
    ratio = r.get("vix_ratio")
    if ratio is not None:
        shape = ("inverted: near-term fear", "倒挂：短期恐慌") if ratio >= 1 else \
            ("flat", "走平") if ratio >= 0.97 else ("upward sloping, normal", "正常向上")
        rows.append(("VIX / VIX3M", f"{ratio:.2f}", shape[zh]))
    fg = r.get("fear_greed")
    if fg is not None:
        label = ("extreme fear", "极度恐慌") if fg < 25 else ("fear", "恐慌") if fg < 45 else \
            ("neutral", "中性") if fg <= 55 else ("greed", "贪婪") if fg <= 75 else ("extreme greed", "极度贪婪")
        rows.append(("恐慌与贪婪（按价格计算，0–100）" if zh else "Fear and greed, from prices (0–100)",
                     f"{fg:.0f}", label[zh]))
    cnn = r.get("cnn_fear_greed")
    if cnn is not None:
        rows.append(("CNN 恐慌与贪婪指数" if zh else "CNN Fear & Greed", f"{cnn:.0f}", ""))
    br = r.get("breadth")
    if br is not None:
        total = r.get("sectors") or 11
        n = round(br * total)
        rows.append(("站上 200 日均线的板块" if zh else "Sectors above their 200-day average",
                     f"{n} / {total}", ("多数" if zh else "most") if n > total / 2 else ("少数" if zh else "few")))
    trend = r.get("spy_trend")
    if trend:
        words = {"up": ("up", "向上"), "down": ("down", "向下"), "mixed": ("mixed", "方向不明")}.get(trend, (trend, trend))
        away = r.get("spy_vs_ema200")
        note = ""
        if away is not None:
            note = (f"距 200 日均线 {away:+.1%}" if zh else f"{away:+.1%} from its 200-day average")
        rows.append(("标普 500 趋势" if zh else "S&P 500 trend", words[zh], note))
    cz = r.get("credit_z")
    if cz is not None:
        state = ("stress", "紧张") if cz <= -2 else ("weak", "偏弱") if cz <= -1 else ("normal", "正常")
        rows.append(("信用（高收益债对国债，z 值）" if zh else "Credit: high yield vs Treasuries (z)",
                     f"{cz:+.1f}", state[zh]))
    rs = r.get("risk_score")
    if rs is not None:
        rows.append(("综合风险分（0 平静，100 紧张）" if zh else "Risk score (0 calm, 100 stress)", f"{rs:.0f}", ""))
    return rows


def _strip(history: list, lang: str) -> str:
    """Past year as an SVG: the background is the regime of each day, the line is SPY."""
    if len(history) < 2:
        return ""
    w, h, pad = 1000, 120, 10
    n = len(history)
    step = w / n
    bands, start = [], 0
    for k in range(1, n + 1):
        if k == n or history[k][1] != history[start][1]:
            bands.append(f'<rect class="r{history[start][1]}" x="{start * step:.1f}" y="0" '
                         f'width="{(k - start) * step + 0.5:.1f}" height="{h}"/>')
            start = k
    lo, hi = min(x[2] for x in history), max(x[2] for x in history)
    span = (hi - lo) or 1.0
    pts = " ".join(f"{(k + 0.5) * step:.1f},{pad + (hi - x[2]) / span * (h - 2 * pad):.1f}"
                   for k, x in enumerate(history))
    # month labels in HTML under the chart, so they keep their size when the chart is stretched to the page
    ticks, seen = [], None
    for k, x in enumerate(history):
        d = date.fromisoformat(x[0])
        if d.month != seen and d.month % 3 == 1:
            label = f"{d.month} 月" if lang == "zh" else f"{d:%b}"
            if d.month == 1:
                label = f"{d.year} 年 1 月" if lang == "zh" else f"Jan {d.year}"
            pct = 100 * k / n
            where = f"left:{pct:.1f}%" if pct < 90 else "right:0"
            ticks.append(f'<span style="{where}">{label}</span>')
        seen = d.month
    first, last = history[0], history[-1]
    if lang == "zh":
        alt = f"过去一年的市场状态和 SPY：{_short(first[0], 'zh')} 收于 {first[2]:.0f}，{_short(last[0], 'zh')} 收于 {last[2]:.0f}"
    else:
        alt = f"Regime and SPY over the past year: {first[2]:.0f} on {_short(first[0], 'en')}, {last[2]:.0f} on {_short(last[0], 'en')}"
    return (f'<svg class="strip" viewBox="0 0 {w} {h}" preserveAspectRatio="none" role="img" '
            f'aria-label="{html.escape(alt)}">{"".join(bands)}'
            f'<polyline points="{pts}" fill="none" vector-effect="non-scaling-stroke"/></svg>'
            f'<div class="ticks" aria-hidden="true">{"".join(ticks)}</div>')


def render(snap: dict, lang: str) -> str:
    """The market block for one language."""
    zh = lang == "zh"
    name, stance, rule = REGIME[snap["regime"]][lang]
    acc, ev = snap["account"], snap["events"]
    e = html.escape
    parts = []
    if zh:
        parts.append(f'<p class="asof">美股 {_day(snap["as_of"], "zh")}收盘，每个交易日收盘后更新</p>')
        parts.append(f'<h2 id="market-today">今天的市场：{e(name)}</h2>')
        since = f'从 {_short(snap["since"], "zh")}起处于{e(name)}状态（{snap["days"]} 个交易日）'
        if snap.get("before"):
            b = snap["before"]
            since += f'，之前 {b["days"]} 个交易日是{REGIME[b["regime"]]["zh"][0]}'
        parts.append(f'<p class="stance"><span class="sw r{CODES[snap["regime"]]}"></span><b>{e(stance)}</b>{since}。</p>')
    else:
        parts.append(f'<p class="asof">US stocks at the close of {_day(snap["as_of"], "en")}. Updated after every close.</p>')
        parts.append(f'<h2 id="market-today">The market today: {e(name.lower())}</h2>')
        since = f'{e(name)} since {_short(snap["since"], "en")} ({snap["days"]} trading day{"s" if snap["days"] != 1 else ""})'
        if snap.get("before"):
            b = snap["before"]
            since += f', {REGIME[b["regime"]]["en"][0].lower()} for the {b["days"]} before that'
        parts.append(f'<p class="stance"><span class="sw r{CODES[snap["regime"]]}"></span><b>{e(stance)}</b> {since}.</p>')
    parts.append(f"<p>{e(rule)}</p>")

    rows = "".join(f'<tr><td>{e(a)}</td><td class="num">{e(b)}</td><td class="muted">{e(c)}</td></tr>'
                   for a, b, c in _readings(snap["readings"], lang))
    head = ("今天的读数", "数值", "") if zh else ("Reading", "Value", "")
    readings = (f'<table class="readings"><thead><tr><th>{head[0]}</th><th class="num">{head[1]}</th><th></th>'
                f'</tr></thead><tbody>{rows}</tbody></table>')
    erows = []
    for x in ev:
        label = EVENTS.get(x["kind"], (x["kind"], x["kind"]))[zh]
        if x["estimated"]:
            label += "（预估日期）" if zh else " (date estimated)"
        when = x["time"].replace("close", "收盘" if zh else "at the close")
        erows.append(f'<tr><td class="nowrap">{_short(x["day"], lang)}</td><td>{e(label)}</td>'
                     f'<td class="muted nowrap">{e(when)}</td></tr>')
    ehead = ("接下来的宏观事件", "") if zh else ("Next macro events", "")
    events = (f'<table class="events"><thead><tr><th>{"日期" if zh else "Date"}</th><th>{ehead[0]}</th><th></th>'
              f'</tr></thead><tbody>{"".join(erows)}</tbody></table>') if erows else ""
    parts.append(f'<div class="mkt-cols"><div>{readings}</div><div>{events}</div></div>')

    if zh:
        parts.append("<h3>风险感知账户现在怎么持仓</h3>")
        intro = (f'内置策略、平衡档，在 {acc["symbols"]} 只大盘股上从 {_day(acc["start"], "zh", False)}回测到最近一个收盘日，每天重算一次。'
                 f'这是回测，不是实盘账户。')
        acts = f'进入{e(name)}以来卖出 {acc["sells_since"]} 笔，买入 {acc["buys_since"]} 笔。'
        cols = ("现金和短期国债", "股票", "中期国债（IEF）", "近 3 个月", "近 12 个月")
        stock_cell = f'{_pct(acc["stocks"])}，{acc["positions"]} 只'
        ret3 = f'{_pct(acc["return_3m"], True)}（SPY {_pct(acc["spy_3m"], True)}）'
        ret12 = f'{_pct(acc["return_12m"], True)}（SPY {_pct(acc["spy_12m"], True)}）'
    else:
        parts.append("<h3>What a risk-aware account holds now</h3>")
        intro = (f'The built-in strategy with the balanced profile, backtested on {acc["symbols"]} large caps from '
                 f'{_day(acc["start"], "en", False)} to the last close and re-run every day. A backtest, not a live account.')
        acts = (f'Since the market turned {e(name.lower())} it has sold {acc["sells_since"]} position'
                f'{"s" if acc["sells_since"] != 1 else ""} and made {acc["buys_since"]} buy'
                f'{"s" if acc["buys_since"] != 1 else ""}.')
        cols = ("Cash and T-bills", "Stocks", "Treasuries (IEF)", "Last 3 months", "Last 12 months")
        stock_cell = f'{_pct(acc["stocks"])} in {acc["positions"]} names'
        ret3 = f'{_pct(acc["return_3m"], True)} (SPY {_pct(acc["spy_3m"], True)})'
        ret12 = f'{_pct(acc["return_12m"], True)} (SPY {_pct(acc["spy_12m"], True)})'
    parts.append(f"<p>{e(intro)}{'' if zh else ' '}{acts}</p>")
    values = (_pct(acc["cash"]), stock_cell, _pct(acc["treasuries"]), ret3, ret12)
    parts.append('<table class="holdings"><tbody>'
                 + "".join(f'<tr><th scope="row">{c}</th><td>{v}</td></tr>' for c, v in zip(cols, values, strict=True))
                 + "</tbody></table>")
    legend = "".join(f'<span><span class="sw r{k}"></span>{REGIME[NAMES[k]][lang][0]}</span>' for k in range(4))
    cap = "过去一年：底色是每天的市场状态，线是 SPY。" if zh else "The past year: the background is each day's regime, the line is SPY."
    parts.append(f'<figure class="strip-fig">{_strip(snap["history"], lang)}'
                 f'<figcaption>{cap} <span class="legend">{legend}</span></figcaption></figure>')
    if zh:
        parts.append('<p class="note">在自己电脑上看同样的读数：<code>riskaware regime</code>。状态怎么判断见'
                     '<a href="https://github.com/jackson-cmd/risk-aware-trading-agents/blob/main/docs/DESIGN.md#3-market-regime">设计文档</a>。'
                     '不构成投资建议。</p>')
    else:
        parts.append('<p class="note">The same readings on your computer: <code>riskaware regime</code>. How the regime is '
                     'decided: <a href="https://github.com/jackson-cmd/risk-aware-trading-agents/blob/main/docs/DESIGN.md#3-market-regime">'
                     'the design notes</a>. Not investment advice.</p>')
    return "\n".join(parts)


def inject(page: Path, langs: tuple[str, ...], snap: dict) -> bool:
    text = page.read_text(encoding="utf-8")
    pat = re.compile(r"(<!-- market:today -->)(.*?)(<!-- /market:today -->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"{page}: no <!-- market:today --> block")
    if len(langs) == 1:
        body = render(snap, langs[0])
    else:
        body = "\n".join(f'<div lang="{lang}">\n{render(snap, lang)}\n</div>' for lang in langs)
    new = pat.sub(lambda mt: f"{mt.group(1)}\n{body}\n{mt.group(3)}", text, count=1)
    if new != text:
        page.write_text(new, encoding="utf-8")
    return new != text


def load_json(source: str) -> dict:
    if source.startswith(("https://", "http://")):
        with urllib.request.urlopen(source, timeout=30) as response:  # noqa: S310 (our own site)
            return json.loads(response.read().decode("utf-8"))
    return json.loads(Path(source).read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--from-json", help="render a saved market.json (a path or a URL) instead of computing one")
    ap.add_argument("--synthetic", action="store_true", help="offline demo on synthetic prices")
    args = ap.parse_args(argv)
    if args.from_json:
        snap = load_json(args.from_json)
    else:
        prices = None
        if args.synthetic:
            from riskaware.data.prices import SyntheticPrices

            prices = SyntheticPrices(seed=7, start=date.today() - timedelta(days=900), end=date.today())
        snap = collect(prices=prices)
    (SITE / "market.json").write_text(json.dumps(snap, indent=1) + "\n", encoding="utf-8")
    for page, langs in PAGES.items():
        inject(page, langs, snap)
    print(f"market {snap['as_of']}: {snap['regime']} since {snap['since']}, "
          f"cash {snap['account']['cash']:.0%}, stocks {snap['account']['stocks']:.0%}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Yahoo: a symbol that a threaded download dropped is asked for once more, so breadth and the regime do not
quietly lose a sector ETF."""

from __future__ import annotations

import sys
import types
from datetime import date

import pandas as pd

from riskaware.data.prices import YahooPrices


def _frame(symbols: list[str]) -> pd.DataFrame:
    idx = pd.date_range("2026-01-02", periods=3, freq="B")
    cols = pd.MultiIndex.from_product([symbols, ["Open", "High", "Low", "Close", "Volume"]])
    return pd.DataFrame(1.0, index=idx, columns=cols)


def _fake_yahoo(monkeypatch, drop_when_threaded: set[str], drop_always: set[str] = frozenset()):
    calls: list[tuple[list[str], bool]] = []

    def download(tickers, threads, **_):
        calls.append((list(tickers), threads))
        return _frame([t for t in tickers if t not in drop_always and not (threads and t in drop_when_threaded)])

    monkeypatch.setitem(sys.modules, "yfinance", types.SimpleNamespace(download=download))
    monkeypatch.setattr("riskaware.data.prices.time.sleep", lambda _s: None)
    return calls


def test_a_dropped_symbol_is_fetched_again_without_threads(monkeypatch):
    calls = _fake_yahoo(monkeypatch, drop_when_threaded={"XLP"})
    out = YahooPrices(cache=None)._download(["XLK", "XLP"], date(2026, 1, 1), date(2026, 1, 10))
    assert set(out) == {"XLK", "XLP"} and not out["XLP"].empty
    assert calls == [(["XLK", "XLP"], True), (["XLP"], False)]


def test_a_symbol_yahoo_does_not_have_is_asked_for_only_once_more(monkeypatch):
    calls = _fake_yahoo(monkeypatch, drop_when_threaded=set(), drop_always={"NOPE"})
    out = YahooPrices(cache=None)._download(["XLK", "NOPE"], date(2026, 1, 1), date(2026, 1, 10))
    assert set(out) == {"XLK"} and len(calls) == 2


def test_nothing_is_asked_twice_when_everything_came(monkeypatch):
    calls = _fake_yahoo(monkeypatch, drop_when_threaded=set())
    YahooPrices(cache=None)._download(["XLK", "XLP"], date(2026, 1, 1), date(2026, 1, 10))
    assert len(calls) == 1

"""The website: the Search Console and Bing Webmaster verifications must stay, and the social card must fit GitHub's limits."""

from __future__ import annotations

import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"


def test_search_console_verification_stays():
    assert (SITE / "google3ed451f05041f5f9.html").read_text(encoding="utf-8").startswith("google-site-verification:")
    assert '<meta name="google-site-verification"' in (SITE / "index.html").read_text(encoding="utf-8")


def test_bing_webmaster_verification_stays():
    """Bing re-checks this tag in the home page's <head>; removing it or changing the code drops the verification."""
    head = (SITE / "index.html").read_text(encoding="utf-8").split("</head>", 1)[0]
    assert '<meta name="msvalidate.01" content="38CA98D01ECA41B71334E56072B086B7">' in head


def test_social_card_fits_github_and_link_previews():
    card = SITE / "assets" / "social-preview.png"
    head = card.read_bytes()[:24]
    assert head[:8] == b"\x89PNG\r\n\x1a\n"
    assert struct.unpack(">II", head[16:24]) == (1280, 640)
    assert card.stat().st_size <= 1_000_000, "GitHub takes social previews up to 1 MB"
    html = (SITE / "index.html").read_text(encoding="utf-8")
    assert re.search(r'<meta property="og:image" content="[^"]+/assets/social-preview\.png">', html)


def test_every_og_image_exists():
    for page in SITE.rglob("*.html"):
        for url in re.findall(r'<meta property="og:image" content="([^"]+)">', page.read_text(encoding="utf-8")):
            name = url.rsplit("/assets/", 1)[-1]
            assert (SITE / "assets" / name).is_file(), f"{page.name}: {url}"


def test_llms_txt_lists_every_english_guide():
    """site/llms.txt is the plain-text map that AI search tools read; every English page in the sitemap is in it."""
    text = (SITE / "llms.txt").read_text(encoding="utf-8")
    assert text.startswith("# Risk-Aware Trading Agents\n\n> ")
    pages = re.findall(r"<loc>([^<]+)</loc>", (SITE / "sitemap.xml").read_text(encoding="utf-8"))
    guides = [u for u in pages if u.endswith(".html") and "/zh/" not in u]
    assert guides and all(f"]({u})" in text for u in guides)
    for name in re.findall(r"blob/main/([^)#\s]+)\)", text):
        assert (ROOT / name).is_file(), f"llms.txt links to a missing file: {name}"


def test_indexnow_key_file_matches_the_workflow():
    key = re.search(r"INDEXNOW_KEY: ([0-9a-f]{32})", (ROOT / ".github" / "workflows" / "pages.yml").read_text(
        encoding="utf-8")).group(1)
    assert (SITE / f"{key}.txt").read_text(encoding="utf-8").strip() == key


def test_leaderboard_pages_match_the_entries():
    """The leaderboard tables on the website and assets/data/leaderboard.json are built from leaderboard/; after
    adding an entry, run python scripts/build_leaderboard.py."""
    import subprocess
    import sys

    out = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_leaderboard.py"), "--check"],
                         capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stdout + out.stderr


def _market_script():
    import importlib.util

    spec = importlib.util.spec_from_file_location("build_market_snapshot", ROOT / "scripts" / "build_market_snapshot.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_home_pages_carry_the_market_block():
    """The Website workflow fills the block after every close; without the markers it has nowhere to write."""
    for page in (SITE / "index.html", SITE / "zh" / "index.html"):
        text = page.read_text(encoding="utf-8")
        assert text.count("<!-- market:today -->") == 1 and text.count("<!-- /market:today -->") == 1, page


def test_market_block_renders_both_languages():
    mod = _market_script()
    days = [f"2026-{m:02d}-{d:02d}" for m in range(1, 13) for d in (5, 20)]
    snap = {
        "as_of": "2026-12-14", "generated": "2026-12-14T21:50Z", "regime": "RISK_OFF", "since": "2026-12-10",
        "days": 3, "before": {"regime": "UNCERTAIN", "days": 5},
        "readings": {"sectors": 10, "vix": 24.6, "vix_ratio": 0.98, "fear_greed": 11.0, "cnn_fear_greed": None, "breadth": 0.3,
                     "spy_trend": "mixed", "spy_vs_ema200": -0.044, "credit_z": -3.0, "risk_score": 60.0},
        "events": [{"day": "2026-12-15", "kind": "PPI", "time": "08:30 ET", "estimated": False},
                   {"day": "2026-12-31", "kind": "NFP", "time": "08:30 ET", "estimated": True}],
        "account": {"start": "2025-12-15", "end": "2026-12-14", "universe": "megacap", "symbols": 56,
                    "profile": "balanced", "cash": 0.31, "stocks": 0.65, "treasuries": 0.04, "positions": 15,
                    "return_3m": 0.012, "spy_3m": -0.077, "return_12m": 0.132, "spy_12m": 0.036,
                    "buys_since": 1, "sells_since": 0},
        "history": [[d, k % 4, 600 + k] for k, d in enumerate(days)],
    }
    en, zh = mod.render(snap, "en"), mod.render(snap, "zh")
    assert "The market today: risk-off" in en and "Monday, December 14, 2026" in en
    assert "Jobs report (date estimated)" in en and "+13.2% (SPY +3.6%)" in en
    assert "今天的市场：避险" in zh and "2026 年 12 月 14 日（周一）" in zh and "非农就业报告（预估日期）" in zh
    assert "CNN" not in en  # a reading that did not load is left out, not shown as nan
    assert "3 / 10" in en and "3 / 10" in zh  # breadth out of the sectors that loaded, not a fixed 11
    for block in (en, zh):
        assert "<svg" in block and block.count('class="r') >= 4 and "nan" not in block

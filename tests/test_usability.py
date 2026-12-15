"""Things that make the package easier to use: LLM failures that are seen, a key read from a .env file, the news
default of research runs, run numbers, and parameter grids."""

from __future__ import annotations

import json

import pandas as pd
import pytest
from typer.testing import CliRunner

import riskaware.llm as llm_pkg
from riskaware import __version__
from riskaware.arena import AgentRun, AgentSpec, Arena
from riskaware.cli import app
from riskaware.config import load_key_file
from riskaware.llm import LLMReviewer, explain_error, llm_config
from riskaware.llm.openai_compat import OpenAICompatProvider
from riskaware.research import compare, experiment, periods

from .test_arena import data_factory, fake_quotes
from .test_llm_agents import FakeProvider

runner = CliRunner()


# ------------------------------------------------------------------------------------------------ LLM failures
@pytest.mark.parametrize("error, model, expect", [
    ('HTTP 401: {"error": {"message": "You didn\'t provide an API key. You need..."}}', "gpt-5.6-luna", "no API key"),
    ("OPENAI_API_KEY is not set", "gpt-5.6-luna", "no API key"),
    ('HTTP 401: {"error": {"message": "Incorrect API key provided"}}', "gpt-5.6-luna", "refused"),
    ('HTTP 404: {"error":{"message":"model \\"qwen2.5:3b\\" not found, try pulling it first"}}', "qwen2.5:3b",
     "ollama pull qwen2.5:3b"),
    ('invalid model selection (--model "gemini-3.8-flash-low"): model gemini-3.8-flash-low is not recognized',
     "gemini-3.8-flash-low", "not recognized"),
    ("HTTP 429: rate limit reached", "x", "rate limited"),
    ("ConnectionError: Connection refused", "x", "ollama serve"),
])
def test_explain_error_says_what_to_do(error, model, expect):
    assert expect in explain_error(error, model)
    assert explain_error(error, model, "zh")
    assert explain_error(None) == ""


def test_openai_without_a_key_does_not_call_the_api(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    p = OpenAICompatProvider(llm_config("openai:gpt-5.6-luna"))
    monkeypatch.setattr(p.session, "post", lambda *a, **k: pytest.fail("no request without a key"))
    assert p.complete_json("s", "u", {"type": "object"}) is None
    assert p.last_error == "OPENAI_API_KEY is not set"


def test_failing_llm_review_is_reported_by_the_run_and_the_leaderboard(tmp_path, offline_cfg, monkeypatch):
    offline_cfg.profile_overrides = {"min_conviction": 0.0}
    arena = Arena(tmp_path / "arena", base_cfg=offline_cfg)
    arena.add(AgentSpec(name="judge", strategy="buy_and_hold", llm="ollama:qwen2.5:3b"))
    arena.add(AgentSpec(name="plain", strategy="buy_and_hold", llm="off"))
    assert arena.llm_health("plain") is None
    assert arena.llm_health("judge")["ok"] is None  # no review yet

    monkeypatch.setattr(llm_pkg, "make_reviewer", lambda cfg: LLMReviewer(FakeProvider(fail=True), cfg))
    run = arena.run(["judge"], quote_fn=fake_quotes, data_factory=data_factory)[0]
    assert run.ok and run.llm_asked > 0 and run.llm_down
    assert f"LLM answered 0/{run.llm_asked}" in run.summary()
    health = arena.llm_health("judge")
    assert health["ok"] is False and health["since"] and health["last_ok"] is None
    assert "model is down" in health["problem"]
    rows = {r["name"]: r for r in arena.leaderboard()}
    assert rows["judge"]["llm_health"]["ok"] is False and rows["plain"]["llm_health"] is None


    # the next run gets answers: healthy again, and the last answered day is known
    monkeypatch.setattr(llm_pkg, "make_reviewer", lambda cfg: LLMReviewer(FakeProvider(), cfg))
    run = arena.run(["judge"], quote_fn=fake_quotes, data_factory=data_factory)[0]
    assert run.llm_failed == 0 and "LLM answered" not in run.summary()
    health = arena.llm_health("judge")
    assert health["ok"] is True and health["last_ok"]


def test_agent_run_summary_counts_partial_failures():
    r = AgentRun("a", ok=True, regime="NEUTRAL", equity=1.0, llm_asked=4, llm_failed=1, llm_problem="rate limited")
    assert not r.llm_down and "LLM answered 3/4 (rate limited)" in r.summary()


# ------------------------------------------------------------------------------------------------ keys
def test_key_file_is_read_without_overriding(tmp_path, monkeypatch):
    f = tmp_path / "keys.env"
    f.write_text("MY_TEST_KEY=from-file\nOTHER=1\n", encoding="utf-8")
    monkeypatch.delenv("MY_TEST_KEY", raising=False)
    assert load_key_file(f, "MY_TEST_KEY")
    import os

    assert os.environ["MY_TEST_KEY"] == "from-file" and "OTHER" not in os.environ
    monkeypatch.setenv("MY_TEST_KEY", "already-set")
    assert load_key_file(f, "MY_TEST_KEY") and os.environ["MY_TEST_KEY"] == "already-set"
    assert not load_key_file(tmp_path / "missing.env", "NOT_THERE_KEY")


def test_agent_reads_its_key_from_a_file(tmp_path, offline_cfg, monkeypatch):
    f = tmp_path / ".env"
    f.write_text("OPENAI_API_KEY=sk-from-file\n", encoding="utf-8")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    arena = Arena(tmp_path / "arena", base_cfg=offline_cfg)
    arena.add(AgentSpec(name="luna", strategy="rsi2"))
    with pytest.raises(ValueError, match="no file"):
        arena.set_llm("luna", "openai:gpt-5.6-luna", key_file=str(tmp_path / "nope.env"))
    spec = arena.set_llm("luna", "openai:gpt-5.6-luna", key_file=str(f))
    assert spec.llm_key_file == str(f.resolve())
    import os

    c = arena.config_for(spec)
    assert c.llm.enabled and os.environ.get("OPENAI_API_KEY") == "sk-from-file"
    assert "sk-from-file" not in (tmp_path / "arena" / "agents.yaml").read_text(encoding="utf-8")


# ------------------------------------------------------------------------------------------------ CLI basics
def test_version_flag_and_help_text():
    res = runner.invoke(app, ["--version"])
    assert res.exit_code == 0 and __version__ in res.output
    res = runner.invoke(app, ["--help"])
    assert "[dashboard] extra" in res.output and "[mcp] extra" in res.output


def test_strategies_lists_the_parameters():
    res = runner.invoke(app, ["strategies"], env={"COLUMNS": "200"})
    assert res.exit_code == 0 and "max_days=10" in res.output and "research grid" in res.output


# ------------------------------------------------------------------------------------------------ research
@pytest.fixture
def no_news(monkeypatch):
    monkeypatch.setattr(periods, "find_news_file", lambda name: None)


def test_news_defaults_to_off_without_the_headline_file(no_news, tmp_path, monkeypatch):
    monkeypatch.setattr(experiment, "RUNS_DIR", tmp_path / "runs")
    base = ["research", "run", "-s", "swing_trend", "--start", "2026-09-01", "--end", "2026-10-15", "--no-leak-check",
            "--universe", "core"]
    res = runner.invoke(app, base, env={"COLUMNS": "200"})
    assert res.exit_code == 0, res.output
    assert "News off" in res.output
    res = runner.invoke(app, [*base, "--news"], env={"COLUMNS": "200"})
    assert res.exit_code == 2 and "--no-news" in res.output
    runs = experiment.list_runs()
    assert len(runs) == 1 and runs[0]["news"] == "off" and runs[0]["run_id"].endswith("nonews")


def test_a_run_that_asked_for_missing_news_says_so(no_news, tmp_path, monkeypatch):
    monkeypatch.setattr(experiment, "RUNS_DIR", tmp_path / "runs")
    exp = experiment.Experiment(strategy="swing_trend", start="2026-09-01", end="2026-10-15", universe="core",
                                news=True, leak_check=False)
    r = experiment.run_experiment(exp, out_dir=tmp_path / "runs" / "x", chart=False)
    assert r.run_id.endswith("news-missing")
    assert experiment.list_runs()[0]["news"] == "on, no file"


def test_runs_are_found_by_number_or_part_of_the_id(tmp_path, monkeypatch):
    monkeypatch.setattr(experiment, "RUNS_DIR", tmp_path)
    for name in ("20260101-000000-alpha-2026-nonews", "20260102-000000-beta-2026-nonews"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "manifest.json").write_text("{}", encoding="utf-8")
    assert experiment.run_folder("1").name.startswith("20260102")  # 1 = newest
    assert experiment.run_folder("2").name.startswith("20260101")
    assert experiment.run_folder("alpha").name.endswith("alpha-2026-nonews")
    with pytest.raises(FileNotFoundError, match="2 saved experiments match"):
        experiment.run_folder("2026-nonews")
    with pytest.raises(FileNotFoundError):
        experiment.run_folder("9")


def test_param_grid_parsing_and_checks(no_news, monkeypatch):
    assert compare.parse_param_grid(None) == [{}]
    combos = compare.parse_param_grid(["entry=5,10", "max_days=10", "mode=fast"])
    assert combos == [{"entry": 5, "max_days": 10, "mode": "fast"}, {"entry": 10, "max_days": 10, "mode": "fast"}]
    with pytest.raises(ValueError, match="name=value"):
        compare.parse_param_grid(["entry"])
    with pytest.raises(ValueError, match="it takes"):
        compare.grid_jobs(["swing_trend"], ["2026"], [{"max_days": 5}])
    with pytest.raises(ValueError, match="not distributed|no copy|headline"):
        compare.grid_jobs(["swing_trend"], ["2026"], [{}], news="on")
    jobs = compare.grid_jobs(["swing_trend"], ["2026"], [{}])  # auto: off without the file
    assert [j["news"] for j in jobs] == [False]
    monkeypatch.setattr(periods, "find_news_file", lambda name: name)  # as if the headline files were here
    jobs = compare.grid_jobs(["swing_trend", "swing_rsi2"], ["2026", "2022"], [{}], news="both")
    assert len(jobs) == 8 and {j["news"] for j in jobs} == {False, True}
    assert [j["news"] for j in compare.grid_jobs(["swing_trend"], ["2026"], [{}])] == [True]


def test_grid_runs_every_combination_into_one_table(no_news, tmp_path):
    jobs = compare.grid_jobs(["swing_rsi2"], ["2026"], compare.parse_param_grid(["entry=5,10"]), news="off",
                             universe="core", start="2026-09-01", end="2026-10-15", leak_check=False)
    table, folder = compare.run_grid(jobs, out_dir=tmp_path / "grid")
    assert len(table) == 2 and set(table["params"]) == {json.dumps({"entry": 5}), json.dumps({"entry": 10})}
    csv = pd.read_csv(folder / "grid.csv")
    assert list(csv["period"].astype(str)) == ["2026", "2026"] and (folder / "grid.md").is_file()
    assert all((folder / name / "manifest.json").is_file() for name in csv["folder"].map(lambda p: p.split("/")[-1]))

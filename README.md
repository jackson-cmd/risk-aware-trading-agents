<!-- mcp-name: io.github.jackson-cmd/risk-aware-trading-agents -->

<div align="center">

<img src="site/assets/banner.svg" alt="Risk-Aware Trading Agents · 风险感知交易智能体: a benchmark and leaderboard for LLM trading agents with news replayed by the minute it was published, and AI trading agents for US stocks" width="100%">

## A benchmark for LLM trading agents, with news replayed by the minute it was published

Most news backtests join headlines to prices by calendar date, so a headline published after the close gets traded at that close. Here each headline arrives at the minute it was published and orders fill at the next open. The same package runs AI trading agents for US stocks that check the macro calendar, the fear index and verified news before they buy.

[🌐 Website](https://jackson-cmd.github.io/risk-aware-trading-agents/) · [🏆 LLM leaderboard](https://jackson-cmd.github.io/risk-aware-trading-agents/leaderboard.html) · [📖 Full guide](docs/guide.md) · [中文说明 → README_zh.md](README_zh.md) · [Changelog](CHANGELOG.md)

[![CI](https://github.com/jackson-cmd/risk-aware-trading-agents/actions/workflows/ci.yml/badge.svg)](https://github.com/jackson-cmd/risk-aware-trading-agents/actions/workflows/ci.yml) [![PyPI 0.11.1](https://img.shields.io/badge/pypi-0.11.1-e5534b.svg)](https://pypi.org/project/risk-aware-trading-agents/) [![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-2ea043.svg)](LICENSE) [![Dataset on Hugging Face](https://img.shields.io/badge/dataset-Hugging%20Face-ffcc4d.svg)](https://huggingface.co/datasets/jacksonwangpro1/rta-bench-llm-trading-benchmark) [![jackson-cmd/risk-aware-trading-agents MCP server](https://glama.ai/mcp/servers/jackson-cmd/risk-aware-trading-agents/badges/score.svg)](https://glama.ai/mcp/servers/jackson-cmd/risk-aware-trading-agents)

<img src="site/assets/demo_en.gif" alt="A 16-second tour: the market regime, today's signals, how a decision was made, paper-trading agents ranked against SPY, a backtest, the news a backtest saw, cross-verified news, and a research run with its look-ahead check" width="100%">

<sub>Screens from the dashboard and from <code>riskaware research run</code> on the bundled 2026 data. A backtest shows what a strategy would have done, not what it will do.</sub>

</div>

## 🚀 Quick start

```bash
pip install "risk-aware-trading-agents[dashboard,mcp]"   # Python 3.10+
riskaware dashboard                                   # web UI on http://localhost:8501, English and 中文
riskaware regime                                      # market regime, VIX, fear & greed, next FOMC / CPI / jobs report
riskaware scan                                        # today's signals, each with its reasons
riskaware agents init && riskaware agents run         # four paper-trading agents, ranked against SPY
riskaware research run -s swing_trend --period 2022   # a strategy in the 2022 bear market, with a look-ahead check
```

No account or API key is needed, and `--lang zh` gives Chinese output. Docker: `docker run --rm -p 8501:8501 ghcr.io/jackson-cmd/risk-aware-trading-agents dashboard`. Nothing to install: [![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/jackson-cmd/risk-aware-trading-agents). More commands, Docker Compose and installing from source are in the [full guide](docs/guide.md#-quick-start).

## Why it is different

- **News by the minute, not by the date.** A headline published before the 16:00 New York close counts that day, one published after it counts the next trading day, and orders fill at the next open. On one simple headline rule in 2026, joining news by calendar date made **+32.0 bp** per trade and joining it by publication time made **-6.7 bp**: the whole apparent edge came from headlines published after the close. [Why →](https://jackson-cmd.github.io/risk-aware-trading-agents/news-backtesting.html)
- **A look-ahead check on every run.** Each research run is repeated with every price and headline after three cut days replaced by random ones, and the decisions made before each cut must not change.
- **A public leaderboard of LLM trading agents.** Llama, GPT, Claude and Gemini trade the 2020 crash, the 2022 bear market and 2026, blind and with names, and only the days after a model's training cutoff are ranked. Claude Haiku 4.5 leads 2026 with +7.2%, still behind SPY's +12.1%. [Leaderboard →](https://jackson-cmd.github.io/risk-aware-trading-agents/leaderboard.html)
- **Agents that keep cash and do not panic-sell.** Four agents read the market regime, the chart, the earnings and the news; a fixed risk manager keeps at least 30% in cash and T-bills, and only a disaster the company itself confirms (or an optional hard stop) can force a sale. [How it works →](docs/guide.md#-how-it-works)

## 📈 Results

| Test | Strategy | Result | SPY |
|---|---|---|---|
| January 2018 to November 2026 | risk-aware agent | **10.4%** a year, worst drop **-18.2%** | 14.1% a year, -33.7% |
| 2026 to November 11, with news | risk-aware agent | **+15.9%**, worst drop **-5.3%** | +12.1%, -8.9% |
| 2026 to November 11 | trend following, best of five swing rules | **+21.1%** | +12.1% |
| 2026, after each model's cutoff | best LLM agent (Claude Haiku 4.5) | +7.2% | +12.1% |

In a long bull market the agent earns less than the index because it always keeps 30% in cash, and it falls about half as far. The stock list is today's large caps, so the numbers carry survivorship bias, and no swing rule won every year. Full tables, charts and the commands that reproduce them: [backtest](docs/guide.md#-backtest) and [research kit](docs/guide.md#-research-kit).

## What you can do

| You want to | Start with | Guide |
|---|---|---|
| Watch the regime, signals, agents and backtests in a web UI | `riskaware dashboard` | [screenshots](docs/guide.md#-screenshots) |
| Run paper-trading agents every trading day, ranked against SPY | `riskaware agents init` | [agents](docs/agents.md) |
| Backtest with news replayed by publication time | `riskaware backtest --news` | [news in backtests](docs/news-history.md) |
| Run experiments on the frozen 2020, 2022 and 2026 markets | `riskaware research run` | [research kit](docs/research.md) |
| Put a model on the LLM leaderboard | `riskaware research submit` | [leaderboard](docs/leaderboard.md) |
| Let Claude, Codex or Gemini write and test a strategy you describe | `riskaware mcp-setup claude-desktop --apply` | [MCP server](docs/guide.md#-mcp-server), [strategy lab](docs/strategy-lab.md) |
| Write your own strategy in Python | `riskaware new-strategy my_dip` | [custom strategies](docs/custom-strategies.md) |
| Check your agents from your phone | `riskaware phone on` | [phone](docs/phone.md) |
| Trade through Alpaca, Interactive Brokers, Schwab or six other brokers | `riskaware init` | [brokers](docs/brokers.md) |

<sub>If you were looking for an AI trading bot for US stocks, a backtester with historical news and no look-ahead bias, a point-in-time dataset of prices, VIX and headlines for 2020, 2022 and 2026, a benchmark and leaderboard for LLM trading agents, an MCP server for trading research, or paper-trading agents for Alpaca and other brokers: it is all here, open source.</sub>

## 🆕 What's new

- **0.11** · **Experiments in one command**: `riskaware research grid` runs every strategy × period × parameter value into one table, each run with its look-ahead check, and an agent whose LLM stops answering is now flagged with the fix. [How →](docs/research.md)
- **0.10** · **Open news you may share**: `riskaware news-history collect` gathers SEC, Federal Reserve, FDA, BEA, BLS and CFTC releases and GDELT finance headlines, each with the time it was first seen. [How →](docs/news-history.md#open-news-you-may-share)
- **0.9** · **The dashboard on your phone**, at home or away, through Tailscale and an access code. [How →](docs/phone.md)

Every release is in the [changelog](CHANGELOG.md).

## 🔒 Safety

Paper trading is the default. A live order needs `execution.mode: live` in the config, `--live` on the command line and a typed confirmation, and `riskaware halt` blocks every order until `riskaware resume`. API keys stay in `.env`, and the dashboard only listens on this computer. [All the guards →](docs/guide.md#-safety)

## ❓ FAQ

<details>
<summary>Backtesting with news, historical news data, a free point-in-time dataset, testing LLM trading agents, paper trading, phones and brokers</summary>

Longer answers on the website: [backtesting with news without look-ahead bias](https://jackson-cmd.github.io/risk-aware-trading-agents/news-backtesting.html) · [point-in-time market data for 2026](https://jackson-cmd.github.io/risk-aware-trading-agents/point-in-time-market-data.html) · [testing LLM trading agents](https://jackson-cmd.github.io/risk-aware-trading-agents/llm-trading-agents.html).

### How do I backtest a trading strategy with news, without look-ahead bias?

Run `riskaware backtest --news`, or `riskaware research run` for a record you can cite. News is replayed point in time: each day the strategy sees only the headlines and SEC filings published before that day's 16:00 New York close, and its orders fill at the next open. Every research experiment is also run again with a random future after three cut days, and the decisions before each cut must not change. See [news in backtests](docs/news-history.md) and the [research kit](docs/research.md).

### Where can I get historical news data for backtesting?

Start with open news: `riskaware news-history collect` gathers US agency releases, 8-Ks and GDELT finance headlines with the time each was first seen, all of it free to share, and `pull` imports them. `riskaware news-history build` downloads SEC 8-K filings for free, and headlines from a news API with your own key; a CSV with a time, a ticker and a headline works too. Each item keeps its publication time, and backtests replay it point in time. The published results used 2020, 2022 and 2026 headlines for 64 large-cap US stocks (19,618, 29,300 and 16,945 items); those are licensed and not distributed, but the same rules run on yours. See [docs/news-history.md](docs/news-history.md).

### Is there a free point-in-time dataset of US stock prices, VIX and news?

Yes. The research kit holds three frozen periods, 2026 to date, 2022 and 2020, each with daily bars for 64 stocks and 25 ETFs from two years before it and the VIX term structure (VIX9D, VIX, VIX3M, VVIX), with SHA-256 hashes so that a paper can cite the exact data. The news is the exception: the headlines are licensed and not distributed, and the manifests keep their SHA-256 so that a copy can be checked. `riskaware research day 2022-06-13` shows everything that was known at that close. See [what ships](docs/research.md#what-ships).

### How do I evaluate an LLM trading agent fairly?

Let it trade a frozen period (2026, 2022 or 2020) one decision at a time with `riskaware research trade --llm ...`, or with `trading_session_start` over MCP. Each observation holds only what was known at that close, orders fill at the next open, and the run is saved with every order and its metrics against SPY. Blind mode replaces tickers, company names and dates, so the model cannot recall how a stock did. See [LLM agents](docs/research.md#let-an-llm-trade-a-period).

### Can Claude, ChatGPT (Codex) or Gemini backtest my strategy?

Yes, over MCP. Run `riskaware mcp-setup claude-desktop --apply` (or `claude-code`, `codex`, `gemini`), then describe the strategy in words. The assistant writes it as code; the code is checked for dates, tickers and side effects, runs in a separate process, and comes back with metrics, confidence intervals and a look-ahead verdict. See the [MCP server](docs/guide.md#-mcp-server) and the [strategy lab](docs/strategy-lab.md).

### Does news sentiment improve swing trading strategies?

Not in our 2026 test with headline sentiment from one feed. A news filter made each of five common swing strategies (trend following, RSI(2) mean reversion, breakouts, pullbacks, post-news drift) slightly worse, and buying on positive headlines did worse than buying the same price move without them. Trend following made +21.1% against SPY's +12.1%. See the [results](docs/guide.md#-research-kit).

### How do I paper trade before risking real money?

Paper trading is the default. `riskaware run` trades the built-in paper account, `riskaware agents` runs several strategies on simulated money every trading day, and broker paper accounts such as Alpaca's work too. Live trading needs three explicit switches. See [safety](#-safety).

### Can I check my trading agents from my phone?

Yes. The dashboard runs on your computer and your phone opens it through Tailscale, at home or away, after logging in once with an access code; on the same Wi-Fi it works without Tailscale. Paper trading stays the default on the phone too. See [on your phone](docs/guide.md#-on-your-phone).

### Which brokers are supported?

A built-in paper account, Alpaca, Interactive Brokers, Public.com, Charles Schwab, tastytrade, Tradier, Futu/moomoo, Tiger Brokers and Longbridge. See [brokers](docs/guide.md#-brokers).

</details>

## 🤝 Contributing

Issues and pull requests are welcome: new brokers, data sources, strategies, translations. Run `pip install -e ".[dev]" && pytest` before you open a PR, and see [CONTRIBUTING.md](.github/CONTRIBUTING.md). Questions and ideas go to [Discussions](https://github.com/jackson-cmd/risk-aware-trading-agents/discussions), bugs to [Issues](https://github.com/jackson-cmd/risk-aware-trading-agents/issues/new/choose), and security problems to a private report ([SECURITY.md](.github/SECURITY.md)). Everyone here follows the [code of conduct](.github/CODE_OF_CONDUCT.md).

## 📝 Citation

If you use the package or its frozen markets in your research, please cite the repository for now; once the benchmark paper is out, cite the paper. GitHub's **Cite this repository** button gives other formats ([CITATION.cff](CITATION.cff)); for the data, add the period, its version and the SHA-256 from its manifest in `src/riskaware/research/data/`.

```bibtex
@software{risk_aware_trading_agents,
  title   = {Risk-Aware Trading Agents: AI trading agents for US stocks with point-in-time news backtesting},
  author  = {{Risk-Aware Trading Agents contributors}},
  year    = {2026},
  version = {0.11.1},
  url     = {https://github.com/jackson-cmd/risk-aware-trading-agents}
}
```

## ❗ Disclaimer

This software is for research and education. It is not investment advice, and nothing in it is a recommendation to buy or sell any security. Trading involves risk of loss. You are responsible for every order your account sends; test with paper trading first.

## 📜 License

[MIT](LICENSE)

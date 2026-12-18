<div align="center">

<img src="site/assets/banner.svg" alt="风险感知交易智能体 · Risk-Aware Trading Agents：新闻按发布的那一分钟回放的 LLM 交易智能体基准和榜单，以及美股 AI 交易智能体" width="100%">

## LLM 交易智能体基准：新闻按发布的那一分钟回放

大多数新闻回测按日历日期把标题和价格对上，于是收盘后才发布的标题，也会按当天的收盘价成交。这里每条标题都在发布的那一分钟才出现，订单在下一个开盘成交。同一个包里还有一套美股 AI 交易智能体：先看宏观日历、恐慌指数和经过交叉验证的新闻，再决定买不买。

[🌐 项目主页](https://jackson-cmd.github.io/risk-aware-trading-agents/?lang=zh) · [🏆 LLM 模型榜单](https://jackson-cmd.github.io/risk-aware-trading-agents/zh/leaderboard.html) · [📖 完整说明](docs/zh/guide.md) · [English → README.md](README.md) · [更新记录](docs/zh/CHANGELOG.md)

[![CI](https://github.com/jackson-cmd/risk-aware-trading-agents/actions/workflows/ci.yml/badge.svg)](https://github.com/jackson-cmd/risk-aware-trading-agents/actions/workflows/ci.yml) [![PyPI 0.11.1](https://img.shields.io/badge/pypi-0.11.1-e5534b.svg)](https://pypi.org/project/risk-aware-trading-agents/) [![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-2ea043.svg)](LICENSE) [![Dataset on Hugging Face](https://img.shields.io/badge/dataset-Hugging%20Face-ffcc4d.svg)](https://huggingface.co/datasets/jacksonwangpro1/rta-bench-llm-trading-benchmark) [![jackson-cmd/risk-aware-trading-agents MCP server](https://glama.ai/mcp/servers/jackson-cmd/risk-aware-trading-agents/badges/score.svg)](https://glama.ai/mcp/servers/jackson-cmd/risk-aware-trading-agents)

<img src="site/assets/demo_zh.gif" alt="16 秒导览：市场状态、今天的信号、一个决定是怎么做出来的、模拟盘智能体和 SPY 对比、回测、回测看到的新闻、交叉验证新闻，以及一次带防偷看检查的研究实验" width="100%">

<sub>画面来自网页看板，以及在 2026 年数据上运行的 <code>riskaware research run</code>。回测展示的是策略过去会怎么做，不代表以后的收益。</sub>

</div>

## 🚀 快速开始

```bash
pip install "risk-aware-trading-agents[dashboard,mcp]"   # 需要 Python 3.10+
riskaware --lang zh dashboard                         # 网页看板 http://localhost:8501，可切换中英文
riskaware --lang zh regime                            # 市场状态、VIX、恐慌贪婪指数、下次 FOMC / CPI / 非农
riskaware --lang zh scan                              # 今天的交易信号，每条都附理由
riskaware --lang zh agents init && riskaware --lang zh agents run   # 四个模拟盘智能体，和 SPY 比
riskaware --lang zh research run -s swing_trend --period 2022       # 把策略放到 2022 年熊市里跑，带防偷看检查
```

这些命令都不需要券商账户或 API key。Docker：`docker run --rm -p 8501:8501 ghcr.io/jackson-cmd/risk-aware-trading-agents dashboard`。什么都不想装：[![在 GitHub Codespaces 中打开](https://github.com/codespaces/badge.svg)](https://codespaces.new/jackson-cmd/risk-aware-trading-agents)。更多命令、Docker Compose 和从源码安装见[完整说明](docs/zh/guide.md#-快速开始)。

## 和别的项目有什么不一样

- **新闻按发布的那一分钟算，不按日期算。** 纽约时间 16:00 收盘前发布的标题当天就算，收盘后发布的要到下一个交易日才算，订单在下一个开盘成交。2026 年用同一条简单的标题规则，按日历日期对上新闻每笔赚 **+32.0 bp**，按发布时间对上每笔是 **-6.7 bp**：看上去的那点优势全部来自收盘后才发布的标题。[为什么 →](https://jackson-cmd.github.io/risk-aware-trading-agents/zh/news-backtesting.html)
- **每次实验都做防偷看检查。** 每次研究实验都会再跑一遍：三个切点之后的价格和新闻全部换成随机的，切点之前做的决定一个都不许变。
- **公开的 LLM 交易智能体榜单。** Llama、GPT、Claude 和 Gemini 在 2020 年暴跌、2022 年熊市和 2026 年上交易，盲测和实名各一次，只按模型训练截止日之后的日子排名。2026 年 Claude Haiku 4.5 以 +7.2% 领先，仍跑输 SPY 的 +12.1%。[看榜单 →](https://jackson-cmd.github.io/risk-aware-trading-agents/zh/leaderboard.html)
- **始终留现金、不恐慌割肉的智能体。** 四个智能体分别看市场状态、技术面、财报和新闻；规则固定的风控模块让现金加短期国债始终不低于 30%，只有公司自己证实的重大利空（或可选的硬止损）才能强制卖出。[工作原理 →](docs/zh/guide.md#-工作原理)

## 📈 成绩

| 测试 | 策略 | 结果 | SPY |
|---|---|---|---|
| 2018 年 1 月至 2026 年 11 月 | 风险感知智能体 | 年化 **10.4%**，最大回撤 **-18.2%** | 年化 14.1%，-33.7% |
| 2026 年至 11 月 11 日，带新闻 | 风险感知智能体 | **+15.9%**，最大回撤 **-5.3%** | +12.1%，-8.9% |
| 2026 年至 11 月 11 日 | 趋势跟随，五个波段策略里最好的 | **+21.1%** | +12.1% |
| 2026 年，各模型训练截止日之后 | 最好的 LLM 智能体（Claude Haiku 4.5） | +7.2% | +12.1% |

长牛市里智能体始终留 30% 现金，所以收益比指数低，下跌时的跌幅大约只有指数的一半。股票池是今天的大盘股，结果带幸存者偏差；也没有哪个波段策略每年都赢。完整的表格、图和复现命令见[回测](docs/zh/guide.md#-回测)和[研究工具箱](docs/zh/guide.md#-研究工具箱)。

## 能用它做什么

| 你想 | 从这里开始 | 说明 |
|---|---|---|
| 在网页上看市场状态、信号、智能体和回测 | `riskaware dashboard` | [截图](docs/zh/guide.md#-截图一览) |
| 让模拟盘智能体每个交易日自动交易，和 SPY 比 | `riskaware agents init` | [智能体](docs/zh/agents.md) |
| 按发布时间回放新闻做回测 | `riskaware backtest --news` | [用新闻回测](docs/zh/news-history.md) |
| 在冻结的 2020、2022、2026 年市场上做实验 | `riskaware research run` | [研究工具箱](docs/zh/research.md) |
| 把一个模型的成绩放上 LLM 榜单 | `riskaware research submit` | [榜单](docs/zh/leaderboard.md) |
| 用大白话说出策略，让 Claude、Codex 或 Gemini 写代码并测试 | `riskaware mcp-setup claude-desktop --apply` | [MCP 服务器](docs/zh/guide.md#-mcp-服务器)、[策略实验室](docs/zh/strategy-lab.md) |
| 用 Python 写自己的策略 | `riskaware new-strategy my_dip` | [自定义策略](docs/zh/custom-strategies.md) |
| 在手机上看自己的智能体 | `riskaware phone on` | [手机](docs/zh/phone.md) |
| 通过 Alpaca、盈透、嘉信、富途、老虎等九家券商交易 | `riskaware init` | [券商](docs/zh/brokers.md) |

<sub>如果你在找美股 AI 交易机器人、带历史新闻又不偷看未来的回测工具、按时间点记录的 2020、2022、2026 年价格、VIX 和新闻数据、LLM 交易智能体的评测基准和榜单、做交易研究用的 MCP 服务器，或者能接 Alpaca 等券商的模拟盘智能体：这里都有，而且开源。</sub>

## 🆕 新功能

- **0.11** · **一条命令跑完一批实验**：`riskaware research grid` 把「策略 × 时段 × 参数值」全部跑一遍，汇总成一张表，每次运行都带防偷看检查；智能体的 LLM 不再回答时会标出来并给出修法。[怎么用 →](docs/zh/research.md)
- **0.10** · **可以分享的公开新闻**：`riskaware news-history collect` 收集 SEC、美联储、FDA、BEA、BLS 和 CFTC 的发布和 GDELT 的财经标题，每条都记下第一次收到的时间。[怎么用 →](docs/zh/news-history.md#可以分享的公开新闻)
- **0.9** · **在手机上用看板**，在家在外都行，通过 Tailscale 和访问码登录。[怎么用 →](docs/zh/phone.md)

所有版本见[更新记录](docs/zh/CHANGELOG.md)。

## 🔒 安全机制

默认是模拟盘。下实盘订单需要配置里写 `execution.mode: live`、命令行加 `--live`，再手动输入确认；`riskaware halt` 会拦下所有订单，直到 `riskaware resume`。API key 只放在 `.env`，网页看板只在这台电脑上能打开。[全部防护 →](docs/zh/guide.md#-安全机制)

## ❓ 常见问题

<details>
<summary>新闻回测、历史新闻数据、免费的按时间点数据集、怎么评测 LLM 交易智能体、模拟交易、手机和券商</summary>

网站上有更完整的回答：[用新闻回测，不用未来函数](https://jackson-cmd.github.io/risk-aware-trading-agents/zh/news-backtesting.html) · [按时间点记录的 2026 年美股数据](https://jackson-cmd.github.io/risk-aware-trading-agents/zh/point-in-time-market-data.html) · [测试 LLM 交易智能体](https://jackson-cmd.github.io/risk-aware-trading-agents/zh/llm-trading-agents.html)。

### 怎么用新闻回测交易策略，又不用到未来函数（look-ahead）？

用 `riskaware backtest --news`；想要一份可以引用的记录，就用 `riskaware research run`。新闻按时间点回放：每一天，策略只能看到当天纽约时间 16:00 收盘之前发布的标题和 SEC 公告，订单在下一个交易日开盘成交。研究工具箱的每次实验还会把三个切点之后的数据换成随机的再跑一遍，每个切点之前的决定都不能变。详见[用新闻回测](docs/zh/news-history.md)和[研究工具箱](docs/zh/research.md)。

### 回测用的历史新闻数据从哪里来？

先用公开新闻：`riskaware news-history collect` 收集美国机构发布、8-K 和 GDELT 财经标题，每条记着第一次收到的时间，都可以自由分享，`pull` 把它们导入。`riskaware news-history build` 免费下载 SEC 8-K 公告，也可以用你自己的 key 从新闻 API 下载标题；任何包含时间、代码和标题的 CSV 也能导入。每条都保留发布时间，回测按时间点回放。已发布的结论用的是 64 只美国大盘股 2020、2022 和 2026 年的新闻标题（19,618、29,300 和 16,945 条），这些有许可限制、不随包分发，但同样的规则可以跑在你自己的新闻上。详见 [docs/zh/news-history.md](docs/zh/news-history.md)。

### 有没有免费的、按时间点记录的美股价格、VIX 和新闻数据？

有。研究工具箱里有三段冻结的市场：2026 年至今、2022 年和 2020 年，每段都有 64 只股票和 25 个 ETF 从前两年起的日线和 VIX 期限结构（VIX9D、VIX、VIX3M、VVIX），并附带 SHA-256 哈希，论文可以准确引用用到的数据。新闻是例外：标题有许可限制，不随包分发，manifest 里记着它们的 SHA-256，有副本可以核对。`riskaware research day 2022-06-13` 可以看到那天收盘时已知的全部信息。详见[自带哪些数据](docs/zh/research.md#自带哪些数据)。

### 怎么公平地评测一个 LLM 交易智能体？

让它在一段冻结的市场（2026、2022 或 2020 年）上一步一步做决定：用 `riskaware research trade --llm ...`，或者通过 MCP 调 `trading_session_start`。每份观察只包含那天收盘时已知的信息，订单在次日开盘成交，整次运行连同每一笔订单和相对 SPY 的指标一起保存。盲测模式会替换股票代码、公司名和日期，模型没法凭记忆知道某只股票后来怎么样。详见 [LLM 智能体](docs/zh/research.md#让-llm-把一个时段交易一遍)。

### Claude、ChatGPT（Codex）或 Gemini 能帮我回测策略吗？

能，通过 MCP。运行 `riskaware mcp-setup claude-desktop --apply`（或 `claude-code`、`codex`、`gemini`），然后用一句话描述策略。助手会把它写成代码；代码先检查有没有写日期、股票代码和副作用，再在单独的进程里运行，最后给出指标、置信区间和防偷看检查的结论。详见 [MCP 服务器](docs/zh/guide.md#-mcp-服务器)和[策略实验室](docs/zh/strategy-lab.md)。

### 新闻情绪能让波段交易策略更好吗？

在我们 2026 年、只用一个标题来源的测试里不能。给五种常见波段策略（趋势跟随、RSI(2) 均值回归、突破、回调买入、新闻后的惯性）加上新闻过滤，每一个都略差了一点；按正面标题买入，也不如按同样幅度的价格异动买入。趋势跟随赚了 +21.1%，同期 SPY 是 +12.1%。详见[结果](docs/zh/guide.md#-研究工具箱)。

### 不想拿真钱冒险，怎么先模拟交易？

默认就是模拟盘。`riskaware run` 用内置的模拟账户交易，`riskaware agents` 每个交易日用模拟资金跑多个策略，Alpaca 这类券商的模拟账户也能用。实盘交易要打开三个开关才行。详见[安全机制](#-安全机制)。

### 能在手机上看我的交易智能体吗？

能。看板在电脑上运行，手机通过 Tailscale 打开它，在家在外都行，用访问码登录一次即可；在同一个 Wi-Fi 里不装 Tailscale 也能用。手机上默认同样是模拟盘。详见[在手机上用](docs/zh/guide.md#-在手机上用)。

### 支持哪些券商？

内置模拟盘、Alpaca、盈透（Interactive Brokers）、Public.com、嘉信（Charles Schwab）、tastytrade、Tradier、富途/moomoo、老虎证券和长桥。详见[支持的券商](docs/zh/guide.md#-支持的券商)。

</details>

## 🤝 参与贡献

欢迎提 issue 和 PR：新的券商、数据源、策略、翻译都可以。提 PR 前请先运行 `pip install -e ".[dev]" && pytest`，并看一下 [CONTRIBUTING.md](.github/CONTRIBUTING.md)。问题和想法发到 [Discussions](https://github.com/jackson-cmd/risk-aware-trading-agents/discussions)，bug 提到 [Issues](https://github.com/jackson-cmd/risk-aware-trading-agents/issues/new/choose)，安全问题请私下报告（[SECURITY.md](.github/SECURITY.md)）。参与者都要遵守[行为准则](.github/CODE_OF_CONDUCT.md)。

## 📝 引用

如果在研究里用到了本项目或冻结的市场数据，目前请引用代码仓库；基准论文发表后，请改为引用论文。GitHub 页面上的 **Cite this repository** 按钮可以给出其他格式（[CITATION.cff](CITATION.cff)）；引用数据时，再加上时段、它的版本，以及 `src/riskaware/research/data/` 下它的 manifest 里的 SHA-256。

```bibtex
@software{risk_aware_trading_agents,
  title   = {Risk-Aware Trading Agents: AI trading agents for US stocks with point-in-time news backtesting},
  author  = {{Risk-Aware Trading Agents contributors}},
  year    = {2026},
  version = {0.11.1},
  url     = {https://github.com/jackson-cmd/risk-aware-trading-agents}
}
```

## ❗ 免责声明

本软件仅用于研究和学习，不构成投资建议，也不推荐买卖任何证券。交易有亏损风险。账户发出的每一笔订单都由你自己负责，请先用模拟盘测试。

## 📜 开源协议

[MIT](LICENSE)

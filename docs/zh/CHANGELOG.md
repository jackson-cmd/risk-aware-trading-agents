# 更新记录

[English](../../CHANGELOG.md)

## 0.11.1（2026-12-15）

- **板块 ETF 不会再意外地从市场状态里漏掉。** 在新机器上，yfinance 的并行下载可能在它自己的缓存上冲突（"database is locked"）而丢掉一个代码；市场宽度就只按 10 个板块算，恐慌与贪婪指数也跟着变，甚至可能改变市场状态。现在下载漏掉的代码会再单独请求一次。
- 网站首页最上面是今天的市场：市场状态和智能体在这种状态下怎么做、背后的读数、接下来的宏观事件，以及一个回测到最近收盘的风险感知账户现在怎么持仓。每个美股交易日收盘后重建一次；网站上的 `market.json` 是同样的数字。

## 0.11.0（2026-12-14）

- **LLM 复核失败不再悄无声息。** 智能体的模型没有回答时（每日任务里读不到 key、模型没安装或改了名、被限流），智能体照旧按原策略交易，但现在会说出来：每日日志和通知写 `LLM answered 0/10 (no API key: ...)`；`riskaware agents list` 把它标成 `LLM down`，并写出从哪天开始、原因和修法；看板的智能体页顶部显示警告。`Arena.llm_health()` 和排行榜每行的 `llm_health`（MCP 也能拿到）给出同样的信息。没有 key 时请求 OpenAI 会在发出前停下，并说出缺的是哪个变量。
- **`riskaware agents llm 名字 选择 --key-file 路径`**：每次运行都从你已有的 `.env` 文件里读 API key，每日任务（看不到你的终端环境）也能读到；key 不会复制进智能体的设置。
- **`riskaware research grid`**：一条命令跑完「策略 × 时段 × 参数值」的全部组合，`-j` 同时跑几个，每次运行保留完整记录和防偷看检查，另外汇总成一个 `grid.csv` 和 `grid.md`，例如 `riskaware research grid -s swing_rsi2 --period 2026,2022,2020 --param entry=5,10 --param max_days=5,10 -j 4`。参数名写错会在开跑前停下，并列出这个策略能调的参数。`riskaware strategies` 现在也列出每个策略的参数和默认值。
- **研究实验的新闻开关跟着你手上的数据走。** 只有本机有这个时段的新闻文件时，`--news` 才默认打开；没有就不带新闻运行并说明原因，不再出现标着「带新闻」、其实一条新闻都没看到的实验。没有文件却加了 `--news` 会停下并说明怎么补。要了新闻却没有文件的实验，名字以 `...-news-missing` 结尾，`riskaware research runs` 显示为「开，但没有文件」（旧实验也一样）。
- **更容易找到存下的实验**：`riskaware research runs` 给每次实验编号（1 是最新的）并显示最大回撤；`research report` 和 `research analyze` 可以直接用编号，或者只有一个实验含有的一段 id；`--csv 文件` 把全部实验连同设置和指标导出。
- `riskaware --version` 可以用了；`dashboard` 和 `mcp` 的帮助文字重新写出需要哪个 extra（`[dashboard]`、`[mcp]` 之前被终端的格式标记吃掉了）。

## 0.10.1（2026-11-28）

- **公开数据集 Open Market News 已删除。** `riskaware news-history pull` 现在只导入你自己收集的目录（`--from`，默认 `open-news`，和 `collect --out` 的默认值一样），不再从 GitHub 下载；去掉了 `--repo`。`collect` 不变。

## 0.10.0（2026-11-26）

- **可以分享的公开新闻，每小时收集**（[docs/zh/news-history.md](news-history.md#可以分享的公开新闻)）。`riskaware news-history collect` 只读条款允许任何人保存和转载的来源：SEC 新闻稿、执法公告和停牌令；EDGAR 最新公告 feed 里的所有 8-K（公司、按 SEC 列表对上的股票代码、事项编号、受理时间）；美联储、FDA、BEA、BLS 和 CFTC 的发布；以及 GDELT 每 15 分钟一批的数据里，约 50 个商业和财经网站上提到内置股票池里的股票或整个大盘的标题，附 GDELT 的情绪分。每条记下 `published`（来源给的时间）和 `seen`（第一次收到的时间），每个来源每个 UTC 日一个 JSON Lines 文件；一个来源出错不影响其他来源；GDELT 可以用 `--gdelt-from/--gdelt-to` 回补到 2015 年。Open Market News 曾是这个目录在 GitHub 上的版本（0.10.1 已删除），GitHub Actions 每小时更新，收 SEC 新闻稿、美联储、FDA、BEA、CFTC 和 GDELT；SEC（新闻稿以外）和 BLS 拒绝来自 GitHub runner 的请求，这些请在你自己的网络下收集。
- **`riskaware news-history pull`** 把数据集（从 GitHub 流式下载，或者用本地克隆）导入你的新闻库，按 `seen` 记时间，所以不会在能读到之前出现。你收集的 8-K 会变成和 `build --source sec` 一样的 `sec` 条目；其他条目保留发布方，所以 Reuters 和 CNBC 都报道的新闻算两家。
- 股票按公司名或规范写法的代码（`$AAPL`、`(AAPL)`、`NYSE: GE`、`RTX stock`）标注，所以显卡「RTX 5060」不会被当成雷神（Raytheon）。
- WSJ、Yahoo、Reuters 和新闻稿通讯社不允许转载，所以不收；指南里列出了每个来源的条款。

## 0.9.0（2026-11-26）

- **在手机上用看板，在家在外都行**（[docs/zh/phone.md](phone.md)）。新增「手机访问」开关，默认关，在看板新增的 **手机** 页里，也可以用 `riskaware phone on`。手机通过 Tailscale 连回电脑：`tailscale serve` 在你自己的 tailnet 里发布一个 https 地址并转到 127.0.0.1，不向公网开放任何端口；一个按钮（或 `riskaware phone tailscale`）就能开启，tailnet 需要先开 HTTPS 时会给出链接。手机用 8 位访问码登录一次：手动输入，或者扫二维码，二维码链接把访问码放在 `#` 后面，不会出现在服务器日志里；之后拿到一个签名过的 HttpOnly cookie，保持 180 天，常用每周自动续期。同一台设备输错 5 次要等 10 分钟，所有设备合计输错 20 次所有登录暂停 15 分钟；换访问码或「让所有手机退出登录」会换掉签名密钥。显示访问码的 **手机** 页只能在电脑上打开。手机访问打开时，`caffeinate`（macOS）或 `systemd-inhibit`（Linux）阻止电脑因闲置而睡眠。看板可以添加到手机主屏幕，带着自己的图标全屏打开。
- **`riskaware dashboard` 只监听 127.0.0.1。** `streamlit run` 默认监听所有网卡，所以在这之前，同一个 Wi-Fi 里谁都能打开看板、启动智能体、查看账户。`--host 0.0.0.0` 是有意对同一个 Wi-Fi 开放（手机访问打开后，那里的手机仍然要登录）；Docker 镜像在容器里照旧监听 0.0.0.0，GitHub Codespaces 照旧能用。
- 每个页面、文件和 WebSocket 前面都有同一道登录门：看板现在以 Streamlit 的 `st.App` 运行，登录门是它的 ASGI 中间件（`riskaware/phone.py`，纯 ASGI，不加新依赖）。电脑上浏览器的请求照旧放行；经过代理或隧道的、或来自其他地址的请求都算手机。登录门也挡住了 DNS 重绑定。
- `dashboard` 这个 extra 现在要求 Streamlit 1.59 或更新版本（不用额外安装就能运行 `st.App`），并加上画二维码的 `segno`。Streamlit 太旧时看板照常运行，但没有手机访问，并提示怎么升级。
- `docker compose` 改用 `riskaware dashboard --host 0.0.0.0` 启动看板，不再直接调用 Streamlit。

## 0.8.0（2026-11-14）

- **LLM 交易智能体榜单 rta-bench-1**（[榜单](https://jackson-cmd.github.io/risk-aware-trading-agents/zh/leaderboard.html)、[docs/zh/leaderboard.md](leaderboard.md)）。在三个冻结时段上给 LLM 交易智能体定的一套固定基准：六个任务（2026、2022、2020 年，每年盲测和实名各一次），`megacap` 的 56 只股票，每 5 个交易日收盘后决策一次，最多 10 个仓位，新闻按发布时间回放，成交成本按真实情况算。`riskaware research bench --llm ...` 用这个包能调用的任何模型跑任务；`riskaware research submit` 按基准核对一次运行并写出条目（模型的订单、数据哈希、指标、训练截止日之后的成绩、运行分析和记忆检测结果）；`riskaware research leaderboard --verify` 不调用模型就重放核对每个条目。榜单上有六个模型、67 个条目，GPT-5.6 Luna、Gemini 3.5 Flash 和 Llama 3.2 各有三个种子，旁边是五个规则策略、SPY 和等权组合。按训练截止日之后计分，Claude Haiku 4.5 以 2026 年 +7.2%（一个种子）领先；在同样的日子里，没有一个模型跑赢 SPY（+12.1%）或等权组合（+11.4%）。新模型开一个只加 JSON 文件的 PR 就能上榜。
- **研究用的新闻标题不再分发。** 2020、2022、2026 三个时段的新闻文件有许可限制，已从安装包、代码仓库和 Hugging Face 数据集里撤下；用它们做出的结论和数字照样公开，每个时段的 manifest 记着它们的 SHA-256。代码会读你自己的副本：先找 `RISKAWARE_NEWS_DIR`，再找 `~/.riskaware/data/news`（老安装的包目录也会读）。`riskaware research data` 对缺失的新闻文件显示「不随包分发」，不再显示 changed；开着新闻却没有新闻文件的实验会在 notes 和 manifest 里写明。想回放新闻，可以按同样的规则用免费的 SEC 8-K 公告、你自己的新闻 API key 或任意 CSV 建自己的新闻库（`riskaware news-history`）。没有新闻文件时，基准测试会在调用模型之前停下；重放榜单条目不需要新闻文件。
- **新增两个冻结时段：2022 年熊市和 2020 年暴跌。** 除了 2026 年，研究工具箱现在还有 2022 年（SPY -18.2%）和 2020 年（SPY 23 天跌 34%），每段都有前两年起的日线和 VIX 期限结构，新闻用你自己的副本按发布时间回放。所有研究命令、MCP 工具和交易会话都能加 `--period`。LLM 运行和交易会话也有了防偷看检查：在随机的未来上重放模型的回复，每个切点之前它看到的内容不能变。
- **更真实的成交成本**（[docs/zh/costs.md](costs.md)）：在 `riskaware backtest`、`riskaware research run` 和 `riskaware research baselines` 上加 `--costs realistic`（`Experiment` 和 `run_experiment` 里是 `costs="realistic"`），每笔开盘成交付 5 个基点，加隔夜跳空的十分之一，再加平方根市场冲击，一笔订单最多成交这只股票 20 日平均成交量的 1%。默认仍是固定 5 个基点，所有已发布的数字都不变；成交记录新增 `cost_bps` 一列。
- **策略或 LLM 智能体到底靠什么赚钱**（[docs/zh/analysis.md](analysis.md)）：`riskaware research analyze <运行>`（MCP：`experiment_analysis`，服务器的第 22 个工具）读一份保存好的记录，给出每笔买卖之后的超额收益（t 值考虑了同日决策和窗口重叠）、市场/规模/成长/动量暴露和扣掉它们之后剩下的 alpha，以及按持仓时长、行业、市场状态、是否新闻触发和单只股票拆开的盈亏。空头仓位从卖空一直跟到买回，费用和融资利息对到分。
- **新闻因子**（[docs/zh/news-factors.md](news-factors.md)）：`riskaware research factors` 在 2020、2022、2026 年按时间点、从次日开盘起检验十个每日新闻因子和语言模型给标题打的情绪分。没有一个能当交易信号用。按日历日期对齐、收盘到收盘检验时，同样的因子看起来好得多：词典情绪分的秩 IC 从 0.005 变成 0.032，语言模型情绪分从 0.021 变成 0.050，差距主要来自收盘后才发布的新闻。
- **做空和保证金**（[docs/zh/short-margin.md](short-margin.md)）：纯执行、`Experiment`、`riskaware research run/trade --mode` 和 MCP 工具都可以选 `mode="long_short"` 或 `mode="margin"`（Reg T，总敞口最多 2 倍，在下一个开盘追加保证金）；默认仍是 `long_only`，数字一点不变。在 54 次盲测 LLM 运行里，没有一个模型用了给它的杠杆；做空在 2022 年熊市里有帮助，在 2020 年的反弹里有害，改变的主要是智能体的敞口，而不是选股。
- **记忆检测**（[docs/zh/memory.md](memory.md)）：`riskaware research memory --llm <模型> --period 2022 --cutoff <训练截止日>` 把同样的样本实名问一遍、盲测问一遍、再不给数据直接问，判断模型是不是记得某个时段。Claude Sonnet 4.6 记得 2020 和 2022 年股票的涨跌、记不得 2026 年，GPT-5.6 Luna 记得 2022 年，Llama 3.2 3B 看不出记得，所以 2026 年才是这些模型的公平考场。
- **prompt 测试**（[docs/zh/prompts.md](prompts.md)）：`riskaware research prompts` 把 21 个有版本号的 system prompt 变体和包里的 prompt 在同一时段、同一种子上比较，给出 bootstrap 区间、精确符号翻转检验和 Holm 校正，并把收益差拆成持股多少和持哪些股票两部分。第一次 pilot 里，prompt 里写风险规则减少了 2022 年的亏损，几乎都来自少持股，而不是挑得更准。
- **盲测模式也遮住标题里的日期和价位**：公司最有名的人和产品、所有日期和年份都会遮掉，目标价这类每股美元金额按价格同样的比例换算，标题不会再把日期告诉盲测的模型。比较盲测运行时请用同一个版本。
- 榜单条目只公开每条回复里的订单（不带文字理由，也不带模型写错的其他键）；`record.replies_sha256` 已重算，每个条目照样能重放出同样的数字。
- 网站：中英文榜单页、把 rta-bench-1 和其他交易智能体基准逐项对比的页面、覆盖三个时段的数据页、给搜索用的结构化数据、`llms-full.txt`、一个按日历日期对齐新闻能多赚多少的例子，以及公开的 Hugging Face 数据集（价格、榜单的全部条目和基准线）和榜单 Space 的链接。README 开头改为介绍这个基准。
- 发布的版本不再存档到 Zenodo。目前请引用代码仓库，基准论文发表后改为引用论文。

## 0.7.2（2026-11-13）

- **上了官方 MCP Registry**，名称是 `io.github.jackson-cmd/risk-aware-trading-agents`：每次发版上传 PyPI 之后，会把 `server.json` 发布到那里，读取这个注册表的 MCP 客户端和目录就能找到并安装这个服务器。
- **每个版本都附带 Claude Desktop 扩展**：在 Claude Desktop 里打开 `risk-aware-trading-agents-<版本号>.mcpb`，它会用 uv 从 PyPI 安装对应版本（由 `scripts/build_mcpb.py` 生成）。
- `uvx risk-aware-trading-agents mcp` 不用先安装就能启动 MCP 服务器：MCP SDK 现在是基础依赖（`mcp` 扩展仍然可以写，只是不再多装东西），命令也能用包名 `risk-aware-trading-agents` 调用。
- Docker 镜像带上了 MCP Registry 要检查的 `io.modelcontextprotocol.server.name` 标签。

## 0.7.1（2026-11-12）

- **每个版本都有 Docker 镜像**，x86-64 和 ARM（Apple 芯片）都能用：`docker run --rm -p 8501:8501 ghcr.io/jackson-cmd/risk-aware-trading-agents dashboard` 会在 http://localhost:8501 打开网页看板，`docker run -i --rm ghcr.io/jackson-cmd/risk-aware-trading-agents mcp` 通过 stdio 提供 MCP 工具（镜像里现在装了 `mcp` 扩展）。标签有版本号、小版本号和 `latest`。
- 发布全自动：新版本合并到 main 且 CI 通过后，会自动打标签，GitHub Release 附上这份更新记录、wheel 和源码包，再推送镜像。
- **GitHub Codespaces**：开发容器里装好了 Python 3.12，以及看板、MCP、LLM 和测试用的扩展。运行 `riskaware dashboard` 后，8501 端口会在浏览器里打开。
- 修复：智能体的每日任务记下的是它检查的那个交易日，而不是电脑当前的日期，所以 `scheduled_run(now=...)` 不管时钟走到哪里，都是每个智能体每天只跑一次、连续失败三次就停（之前过了纽约午夜测试会失败）。
- 仓库根目录更整洁：Docker 文件移到 `docker/`（`docker compose -f docker/docker-compose.yml up -d` 或 `make docker`），`.env.example` 移到 `examples/`，参与贡献、安全和行为准则说明移到 `.github/`。

## 0.7.0（2026-11-12）

- **研究工具箱**（`riskaware.research`、`riskaware research`、[docs/zh/research.md](research.md)）：安装包里带了一份冻结的 2026 年市场，实验在任何机器上都得出同样的数字。内容是 64 只股票池股票、25 个 ETF、VIX 期限结构（VIX9D、VIX、VIX3M、VVIX）和 4 个跨资产 ETF 从 2024-01-02 到 2026-11-11 的日线（`research/data/market_2026.csv.gz`，1.4 MB，附带记录 SHA-256 的清单；`scripts/build_market_bundle.py` 可以重建），再加上已有的 2026 年新闻。
- `riskaware research day 日期`（MCP `market_day`）：某天收盘时已知的全部信息：市场状态、VIX 期限结构、恐慌贪婪、广度、信用压力和事先公布的宏观日程；每只股票的价格、技术指标、技术形态、收盘前发布的已核实新闻，以及最近一次财报公告。
- `riskaware research run`（MCP `run_experiment`）：在冻结的市场上回测内置策略、策略文件或 AI 写的代码（先检查，再在单独的进程里运行），收盘出信号，次日开盘成交。纯执行规则完全照策略说的做（等额仓位，最多 N 个，只做多）；`--execution risk_aware` 加上风控。报告给出 SPY 和等权组合、beta、alpha、t 统计量、移动块 bootstrap 区间以及样本内外的拆分，并保存记录：清单（数据哈希、版本、commit、设置、策略源码）、指标、净值、成交、每一个决定、report.md 和图。
- 每次实验都做防偷看检查：把三个切点之后的每个价格和每条标题换成随机的再跑一遍，每个切点之前的决定必须一模一样。结论有三种：通过、失败（写出第一个变化的日期和决定）、不可重复。
- LLM 智能体：`riskaware research trade --llm ...` 和 `run_policy` 让模型一步一步交易这段时间，MCP 的 `trading_session_start` / `trading_session_step` 让 Claude 来做。盲测模式隐藏股票代码、公司名和日期。`extra_news` 可以给一次实验加标题，做反事实测试。
- 五种常见的波段策略，可开关新闻：`swing_trend`、`swing_rsi2`、`swing_breakout`、`swing_pullback` 和 `swing_news`，在 `riskaware backtest` 里也能用。`riskaware research baselines` 会开和不开新闻各跑一遍：2026 年趋势跟随赚了 +21.1%（Sharpe 1.44），同期 SPY 是 +12.1%（0.77）；加新闻过滤让每个策略都略差一点。
- 回测引擎可以换用别的下单规则，并在同一份数据上多次运行时复用技术指标。

## 0.6.3（2026-11-12）

- 看板上的长任务改在后台跑：信号页的扫描、回测、智能体的「立即运行」和「全部立即运行」、获取新闻，开始以后切到别的页面或刷新浏览器都不会中断，结果留在原来的页面上。任务在跑的时候，它所在的页面显示进度和已用时间，回测还有「停止」按钮。其他页面顶部有一条提示，列出还在跑或已经跑完的任务，点它就回到结果。同一种任务一次只跑一个。任务由看板进程保管，所以每个打开的标签页看到的都是同一批任务。

## 0.6.2（2026-11-12）

- 看板上每个数字都能点开看说明：每张卡片、每个小标题、每个表格列和每个输入框旁边都有 ?，点开弹窗（浏览器自带的弹出层：点击打开，点窗外或按 Esc 关闭），说明它是什么、怎么算、怎么用，中英文都有。内容照代码和平衡档的默认设置写：市场状态的判定规则、恐慌贪婪和风险分的构成、宏观日历的权重和窗口、技术面（TA）分和各个形态、信心及其分项、财报检查、风控规则、风险档位、新闻分、报道状态、情绪和风险信号，以及回测的各项指标。说明都在 `riskaware/dashboard/glossary.py`。
- 信号页把信心的分项列出来：技术面（TA）、财报、新闻、宏观。
- 「全部指标」表新增一列，解释每个指标。
- 修复：智能体页的 SPY 卡片写着「自第一个智能体开始」，实际用的是排名第一的智能体的开始日期；现在改成最早创建的那个智能体。
- 英文版的板块广度卡片标题改为 Breadth，放得下一行。

## 0.6.1（2026-11-12）

- 看板回测页新增 **回测看到的新闻** 面板。打开回放新闻跑完回测后，选一笔交易（每笔都标出做决定时回测已看到几条新闻），或者任选股票和日期，就能看到：做决定的收盘时刻、策略第二天下的单、新闻分（含已确认和单一来源的报道、风险信号），以及每条报道的美东时间、状态、情绪和来源。默认停在最近一笔有新闻的交易上。
- 新闻页的汇总卡片和新面板共用同一个组件。

## 0.6.0（2026-11-12）

- 安装包自带 2026 年新闻：内置股票池 64 只股票的 16,945 条，2026 年 1 月 1 日到 11 月 11 日（新闻标题 16,249 条，只有标题、时间和股票代码；SEC 8-K 公告 696 份），放在 `riskaware/news/data/news_2026.jsonl.gz`（0.7 MB）。回测加 `--news` 时会和你自己的新闻库一起读；`news.bundled: false` 可以不用它。只有新闻源给新闻标了这只股票、并且标题提到这家公司或代码时才算这只股票的新闻；机器生成的价格汇总没有收。`scripts/build_news_bundle.py` 可以重新生成这个文件。
- 策略实验室：MCP 新工具 `strategy_guide` 和 `backtest_code`，让 Claude、Codex 或 Gemini 根据大白话描述把策略写成代码并回测。代码先检查（代码里不能写日期和股票代码，只能 import 白名单里的模块，不能读写文件、联网、用 `eval`、`getattr` 或私有属性），再放到单独的进程里跑：没有任何 API key，有时间上限，系统支持时还有 CPU 上限；策略代码运行时，审计钩子会拒绝联网、开子进程和访问文件。出错时返回策略里出错的行。`save_as` 把策略存到 `~/.riskaware/strategies/ai/`，之后 `list_strategies`、看板和 `agents_create` 都能用。命令行用 `riskaware lab 文件` 也一样。
- 回测不偷看未来：每天只能看到收盘时刻之前发布的新闻，提前收盘的日子收盘时刻是 13:00；只有日期没有时间的，算那天结束时发布；没有时区的时间按美东时间读（CSV 导入以前默认按 UTC）；日期在未来的新闻被丢掉。指标行现在只存当天数值的副本，`ctx.history()` 返回副本，策略没法再通过背后的数组摸到之后的价格。每条规则都有新测试，另有一个测试把数据截断在每一天重算指标，证明指标没有用到之后的数据。
- 看板的回测页新增 **回放新闻** 开关；保存下来的 AI 策略会出现在回测页和创建智能体的策略列表里。
- MCP 的 `backtest` 工具支持 `news=True`；回测只加载要交易的股票的新闻。
- `news-history status` 把自带的新闻单独列一栏，并打印自带数据的概况。
- README 和网站加上 2026 年带新闻的回测结果（1 月 2 日到 11 月 11 日，megacap）：收益 +15.9%，SPY +12.1%；最大回撤 -5.3%，SPY -8.9%。

## 0.5.0（2026-11-12）

- 不需要 API key：`--llm claude-cli[:模型]`、`codex-cli[:模型]` 和 `gemini-cli[:模型]` 通过 Claude Code、OpenAI Codex、Google 的 Gemini CLI 或 Antigravity 做每次复核，走你已经登录的订阅。工具在一个空的临时文件夹里运行，关掉它的工具调用，要求同样严格的 JSON schema；`--llm-command` 或 `RISKAWARE_*_CLI` 可以换成别的可执行文件或包装脚本。看板的 LLM 选择和 `riskaware llm-check` 也都支持。
- `riskaware mcp-setup claude-desktop | claude-code | codex | gemini | antigravity [--apply]` 打印或直接执行把 MCP 服务器接到对应应用的那一步（Claude Desktop 的配置文件会就地修改并留备份）。
- 回测可以用新闻了：`riskaware news-history` 在本机建一个按发布时间存的新闻库（`~/.riskaware/news`），来源可以是 SEC EDGAR 8-K 公告、你自己的 Benzinga API key 或任何 CSV；`riskaware backtest --news` 按天回放，走和实盘一样的聚类和两家来源交叉验证。美东 16:00 收盘后发布的新闻，第二天才看得到。
- `news-history show 代码 --date 日期` 打印回测在那天收盘时看到的新闻。
- 新的 `core` 股票池（SPY、QQQ 和美股最大的七只股票）和一个用新闻的示例策略（`examples/strategies/news_earnings_drift.py`）。
- `NewsItem.sentiment`：数据源自带的情绪分（例如导入的 CSV）会代替标题情绪词典。
- 用新闻库回测时，`thesis_break` 紧急卖出在回测里也会触发，规则和实盘一样：严重利空要出现在公司自己的 8-K 或通稿里。

## 0.4.0（2026-11-12）

- **行为变化：新闻触发的紧急卖出要公司自己确认。** 严重利空只有在公司自己的 SEC 8-K 公告里出现对应条目，或者公司自己的通稿证实了至少两家独立媒体提前一小时以上报道的消息、并且没有辟谣时，才会触发 `thesis_break` 清仓。两家独立媒体确认的风险信号仍会挡住新的买入、拉低新闻分，但不再强制卖出。别人提出的指控（造假、SEC 起诉、做空报告）本身不会触发强制卖出，兜底靠档位里的硬止损。
- 每个智能体都能配 LLM：`riskaware agents add 名字 --llm openai:gpt-5.6-luna | ollama:qwen2.5:3b | anthropic:模型 | compat:模型`，`riskaware agents llm 名字 选择`，网页看板的新建表单和智能体页也能选。本地模型通过 Ollama 免费运行。
- 每次 LLM 复核都存进智能体的日志（prompt、原始回复、多方意见、空方意见、结论、复核前后的信心分、耗时、token 数）。看板的「决策」页、`riskaware agents why 名字 [股票代码] [--prompt]` 和新的 MCP 工具 `agent_decisions` 都能看到每个决定是怎么做出来的。
- `riskaware llm-check 选择` 发一次示例复核，检查 key 或本地模型能不能用。
- OpenAI 兼容接口的回复改用严格的 JSON schema 输出（接口不支持时依次退回 JSON 模式和普通文本），解析时只读第一个 JSON 对象；gpt-5.x 和 o 系列模型改传 `max_completion_tokens` 和 `reasoning_effort`，不再传温度；请求超时会自动重试一次。
- 每日新开仓和买入上限现在会算上当天早些时候已经开的仓，同一天跑好几次也不会超（回测结果不变）。
- 新闻：一条新闻只有在标题或摘要里提到这家公司或它的股票代码时才算这只股票的新闻，SEC 文件一律算。之前搜索「COST stock」会把所有讲成本（cost）的文章都抓进来，别家公司的新闻还可能给错的股票打上已确认的风险标记（比如高管离职）。内置股票池里的公司都带了常用名称，其他股票用雅虎的公司名（有缓存）。`news.relevance_filter: false` 可以关闭。
- 网页看板：回测图里每个策略始终用同一种颜色；两份 README 和项目主页加了截图一览。
- 通稿分发服务（Business Wire、PR Newswire、GlobeNewswire、Internet Wire、Accesswire、Newsfile 等）算公司自己的渠道，这类新闻的状态是新的 `ISSUER`（公司通稿）。别家媒体转载通稿、几家通稿服务同时发同一份通稿，都不再算独立确认。一份假通稿加上转播它的媒体可以挡住买入，但没法触发强制卖出。
- 识别否定和辟谣：标题里否认、驳斥某条报道，说它是假的、毫无根据、恶作剧，或者说公司没有申请、没有计划申请破产保护的，不再触发标题里提到的风险信号。辟谣自成一条新闻，不会被算成它所否认的那条新闻的发布方；辟谣的来源不比原新闻弱时，会撤销原新闻的风险信号（8-K 公告和别人的指控不会被撤销）。`NewsReport.red_flags_denied` 列出被撤销的信号，`NewsReport.red_flags_backed` 列出触发紧急卖出的信号，命令行、网页看板和 MCP 的 `stock_news` 工具都会显示。
- "Ch. 11""Chap. 11" 也算破产；"restates""restated" 和 "restatement" 一样会拉低新闻分。

## 0.3.0（2026-11-12）

- 模拟盘智能体：给任意策略（内置的或你自己的文件）起个名字，配上风险档位、股票池和初始资金，它就在自己的本地模拟账户里每个交易日自动交易。命令：`riskaware agents init | add | run | list | show | pause | resume | reset | remove`（#5）。
- 不用服务器的每日运行：`riskaware agents schedule --install` 会在 macOS 上装一个 LaunchAgent，在 Linux 上加一行 crontab，在 Windows 上建一个计划任务。每个智能体每个交易日在纽约时间 `execution.run_time` 之后交易一次，电脑睡眠醒来会补跑，节假日自动跳过；出错的智能体最多重试三次，不会影响其他智能体。
- MCP 服务器：`riskaware mcp` 让 Claude、Cursor 或任何 MCP 客户端都能查市场状态、扫描信号、分析个股、看新闻、回测，以及管理模拟盘智能体。没有任何工具能碰实盘账户。
- 新看板：深色交易终端风格，顶部导航，市场状态卡片、恐慌贪婪仪表盘、带迷你走势的指标卡、宏观事件时间线、带净值曲线和操作按钮的智能体排行榜，回测结果在页面刷新后保留。`riskaware dashboard` 会隐藏 Streamlit 的 Deploy 按钮。
- `TradingEngine` 新增 `state_root` 参数，多个账户可以各自保存持仓记录。

## 0.2.0（2026-11-12）

- 回测支持期权：在模型估算的隐含波动率上用 Black-Scholes 定价，支持买入看涨和看跌、卖现金担保看跌、卖备兑看涨，每天估值，处理到期、行权和备兑股票被买走（#1）。
- 期权风控：每个档位有权利金总额和单笔上限；卖看跌的保证金不占用现金底线，并计入单票上限；为已卖出看涨担保的股票不会被卖掉。
- 新策略：`aggressive_calls` 和 `wheel`（期权），`momentum_rotation`、`donchian_breakout`、`bollinger_reversion`、`fear_greed_dca`（股票）。
- 模拟盘和实盘运行会跳过期权订单并给出提示；期权目前只支持回测。
- 修复：备兑看涨可能建立在同一轮刚卖出的股票上；所有已平仓交易金额都是 0 时，平均持仓天数的计算会出错。

## 0.1.0（2026-11-11）

首个公开版本。

- 宏观市场状态引擎：VIX、VIX 期限结构、板块广度、信用偏好、避险需求、自算的恐慌贪婪指数、CNN 恐慌贪婪指数，以及 FOMC / CPI / 非农 / PPI / GDP / PCE 日历（内置 2015–2027 年的 FOMC 和 2010 年以来的 BLS 发布日期）。
- 技术面智能体：EMA 50/100/200 支撑、均值回归、财报过关才抄底、突破和趋势延续；止盈和趋势减仓。
- 基本面智能体（财报质量）和交叉验证的新闻智能体（Finviz、Google News、Nasdaq、Seeking Alpha、Yahoo、SEC 8-K）。
- 风控：30% 现金 + 短期国债底线，单票 / 行业 / 投机仓上限，分批建仓且减仓后可重建，国债仓位，闲置现金买短期国债 ETF，回撤暂停，按市场状态定的规则（不确定时不卖出）。
- 券商：内置模拟盘、Alpaca、Public.com、Tradier、Interactive Brokers、Charles Schwab、tastytrade、Futu / moomoo、Tiger Brokers、Longbridge。
- 回测器，带 HTML 报告和策略对比；自定义策略的加载器和模板。
- 可选的 LLM 多方 / 空方 / 裁判复核（Anthropic SDK 或任何 OpenAI 兼容接口），影响幅度有上限。
- 双语的命令行、看板、报告、文档和网站（English / 中文）。

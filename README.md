# 临床证据雷达 · Clinical Evidence Radar

追踪关键临床试验结果与权威机构最新临床指南的独立静态站点，部署为博客子页面：

https://forrestgump618.github.io/clinical-evidence-radar/

与 Echo 博客、AI4S 雷达同属科研站点网络；同网络的 [BioLib](https://forrestgump618.github.io/BioLib/) 聚焦形式化生物学与自动发现。

## 检索与追踪

从首页进入「检索与追踪」，按题名、机构、学科、干预或 DOI、PMID、NCT 查询。关键词之间用空格分隔；勾选「含原始摘要」后才下载完整的摘要索引。检索链接只包含条件，追踪记录和上次查阅时间保存在当前浏览器，最多 16 组。再次打开已保存的条件，查看新增记录、题名、摘要、入组、状态与结局变化。这里的查新基于本网站快照，并非对外部数据库全量检索。

新增 Europe PMC 的随机对照试验、Ⅲ 期研究、系统综述与荟萃分析、Cochrane 综述四组查询，每三小时各取最近 8 条符合条件的结果。Nature 订阅失败时按刊名补采并单独标记。另接入 FDA 原始申请批准、召回报告和 EMA 新药意见、评估报告更新，每六小时刷新。在同一份审批提交中复核申请类型和批准状态，区分审评意见与正式批准。接口资料见 [Europe PMC](https://europepmc.org/RestfulWebService)、[Drugs@FDA](https://open.fda.gov/apis/drug/drugsfda/)、[FDA Enforcement](https://open.fda.gov/apis/drug/enforcement/) 与 [EMA RSS](https://www.ema.europa.eu/en/news-events/rss-feeds)。

同一文献优先按 DOI 合并，缺失时参考 PMID，保留来源与最早收录信息。共享登记号的不同文献仅关联展示。首页从 AI 高分研究、指南和已公布结果的试验中选出四项，按评分乘以 45 日半衰期的时间权重排序并优先覆盖不同学科。规则预评只衡量信息完整性，不按显著性判断结论。

本地构建后运行 `python scripts/check_budget.py dist`。可选的交互测试需另装 Playwright 和 Chromium，命令为 `python scripts/check_interactions.py dist`。

## 功能

- **临床试验**：ClinicalTrials.gov API v2 的 II/III 期近期公开结果 + 关键 III 期在研试验 + 含中国地区研究中心的 III 期关键试验；并接入 **EU CTIS 欧盟临床试验信息系统**公开 API。
- **临床指南**：PubMed E-utilities 最新 guideline / practice guideline / consensus 文献 + WHO、NICE、USPSTF、CDC、ASCO、ESMO、ACC/AHA、ESC、KDIGO、IDSA 等权威机构指南检索 + 中国指南与共识检索。
- **关键临床会议**：维护 33 个国际关键会议日历（ASCO、ESMO、AACR、ASH、SABCS、ACC、AHA、ESC、EASD、ADA、ATS、ERS、EASL、AASLD、ASN、EULAR、ACR、AAN、SGO、ESGO、ESICM、ESTRO、IDWeek 等）；从 The ASCO Post RSS 采集 ASH 2026、SABCS 2026 等代表性会议成果，并做 AI 证据预评与中文摘要。
- **新药与临床解读**：新增「新药与解读」栏目。药企/产业资讯来自 AstraZeneca 官方新闻中心、PR Newswire Health、Endpoints News、BioPharma Dive、GEN、Labiotech、PharmaTimes、Pharmaceutical Business Review；监管动态来自英国 MHRA、美国 CDC；技术博客来自 Google DeepMind、Google Research、Microsoft Research、Hugging Face、NVIDIA、AWS ML、GitHub AI、BAIR、Simon Willison、Latent Space、MIT Technology Review；微信公众号通过公开 Wechat2RSS 镜像纳入上海器审、阿司匹林42195米、胡大一谈医说病以及机器之心、量子位、新智元、PaperWeekly、集智俱乐部及多家科技公司技术团队。所有资讯/解读均按临床、药物、试验关键词筛选，并明确标注为二手线索。
- **医学学科**：19 个学科（含综合/其他），自动规则分类并在首页、全部记录、学科页、会议页展示；可按学科、内容和证据价值筛选。
- **结果明确性**：AI 判断 clear / moderate / unclear / pending 并给出理由。
- **证据价值**：AI 给出 practice_changing / high / moderate / low / insufficient 与 0–100 分及理由。
- **是否新增证据**：yes / no / uncertain 及对照既有证据的理由。
- **中文速读**：AI 同步输出中文标题与要点摘要；卡片、列表、详情页均可显示。
- **规则预评**：未完成 AI 评估时显示明确的规则预评，不把规则分当 AI 分；后台按内容哈希缓存，每轮补评。
- **读者讨论**：Utterances + GitHub Issues；阅读评论无需后端，写入需 GitHub 登录和仓库一次性安装 Utterances App。
- **继承科研站点的优秀交互**：扁平浅色界面、暗色主题、自定义指针与点击微环、搜索（⌘K）、本地收藏、加载更多保持滚动位置、学科横栏鼠标边缘自动滚动、来源健康状态、开放 JSON/llms.txt、GitHub Actions 自动更新、浏览器版本轮询。

## 数据与安全

- DeepSeek API Key 仅通过 GitHub Actions Secret `DEEPSEEK_API_KEY` 注入，从未写进仓库；模型 `deepseek-flash`。
- AI 评估缓存位于 `archive/assessments.json`；长期目录在 `archive/history.json`；首次发现记忆在 `state/seen.json`。
- 更新流程：Actions 采集 → 规则分类 → AI/规则预评 → 生成静态 `dist/` → 机器人提交状态/缓存 → GitHub Pages 发布。页面每 60 秒检查 `data/meta.json` 版本并静默切换。
- 本页面只做研究信息追踪与 AI 预评，不构成医疗建议。

## 规模化数据架构（v2）

列表首屏不再下载全量 `items.json`，改为按需、分片、可缓存的静态文件：

- `data/index/<view>/<page>.json`：每页 40 条的紧凑索引，按最新/评分、内容类型、学科、解读分组预生成视图；前端每次只取第一页，点击“加载更多”再请求下一页。
- `data/details/<bucket>.json`：详情分片，只在打开文章时加载；评估理由、局限、要点、主要结局与原始元数据均在详情中。
- `data/abstracts/<bucket>.json`：原始摘要独立分片。原始摘要不仅存在于详情页，也保留在搜索索引中；列表卡片提供「原文摘要」按钮，可直接按需展开，无需进入详情。
- `data/search.json`：搜索索引延迟到用户打开搜索框时才加载，包含完整原始摘要用于全文检索。
- `data/catalog.json`：收藏页按需解析历史收藏 id 的精简目录。
- `data/archive/YYYY-MM.json`：按月归档的精简目录，供长期浏览/API 使用。
- `data/items.json`：完整公开数据仍保留作为兼容 API；网页运行时不再加载它。
- 所有版本化数据 URL 带 `?v=<data_version>`；`meta.json` 保持小体积并检查版本。浏览器用 IndexedDB 缓存版本化索引、详情、摘要与搜索索引；新版本到达时清理旧版本缓存。再次访问先显示本地缓存，同时后台检查新版本。
- CI 使用 `scripts/check_budget.py` 检查首屏/分片/搜索/静态资源的 gzip 预算。

## 本地运行

```bash
pip install -r requirements.txt
python scripts/refresh.py --dist dist --state state --archive archive
python -m http.server 8790 --directory dist
```

## 高质量信源与热点聚合（2026-12-17 修订）

- 历史版本的来源目录曾包含 **112 个来源定义**：12 个核心采集器（ClinicalTrials.gov、EU CTIS、PubMed 权威指南、ASCO Post、药企/监管/技术博客/公众号等）+ 100 个高选择性公开 RSS/Atom 来源。
- **明确排除 MDPI 与 Frontiers**：目录加载器、采集条目、跨源转载（carry-forward）与历史归档均设置强制黑名单；旧快照与归档中的 MDPI/Frontiers 条目会被主动清除，不靠自然过期。
- 高质量目录包括：Nature Portfolio、The Lancet 系列、NEJM、JAMA/BMJ 系列专刊、Cell Press、Science / Science Advances / Science Immunology / Science Robotics、PLOS 高选择性专刊（不含 PLOS ONE）、eLife、AHA 与 ASCO 系列期刊、Oxford/UK Government 官方卫生机构、WHO、哈佛医学院等。Markets/press aggregator 类来源（Medical Xpress、ScienceDaily）与广谱预印本不再进入临床站。
- 开放期刊目录按 **2 小时节奏交错轮询**，只保留临床研究相关的最新摘要；新增「期刊研究 / 预印本研究」类型并进入同一套 AI 证据评估队列。
- 新增 `data/hot.json` 与「热点聚合」页面：算法借鉴 AIHOT 开源引擎（MIT）：48 小时窗口、24 小时半衰期、`heat = Σ 0.5^(age_hours/24)`、每个独立来源/账号最多计一次、至少两个独立来源参与；提供新事件/快速升温/升温中徽章、6 小时趋势、渠道构成与单条热度速递。
- 归组为确定性本地算法（共享 DOI/PMID/NCT/arXiv 标识或题名显著词相似度），不依赖模型、向量库或付费抓取；详见 `ce/hotscore.py`。


## V2 audit branch (`v2-audit-upgrade`)

- Add-only protocol v2 (`ce/protocol_v2.py`): `schema_version=2`, `content_id/canonical_id/event_id`, topics/entities, optional `evidence_dimensions`, `source_urls`; legacy fields unchanged.
- Identity-first event/hot v2 (`ce/hotscore.py`): DOI/PMID/NCT/arXiv/GitHub priority → exact title → high-threshold significant-token similarity; source dedupe; `importance` separated from propagation `heat`; `version_history/update_count`; `rank_score = .55*importance + .45*propagation`.
- AI assessment prompt/parser now requests 6 explainable `evidence_dimensions` (score or null + reason); old cached assessments remain and are shown as “dimension not yet provided” in MedNote.
- RSS news collectors extract only feed-declared image URLs (`media:content/enclosure/media:thumbnail`) with credit/source metadata.
- Tests: `python -m unittest discover -s tests -p "test_*.py"` → 14 passing locally (5 original + 7 hotscore v2 + 2 protocol v2).
- Local build validated into `qa/v2branch-dist`; not merged/pushed/deployed. Rollback/deploy notes in workspace `deliverables/v2/05-migration-deployment-rollback.md`.

- Targeted upstream web V2 UI: `evidence_dimensions` bars (unknown kept as 未知), event scientific importance, update count/version labels and event id in hot cards; tests `tests/test_web_v2.py`.

## SEO、访问统计与独立周报

- `ce/publisher_extras.py` 在 `publish()` 内生成可抓取静态文章页（`items/<id>.html`，canonical/OG/JSON-LD）、`weekly/` 独立周报（最新与历史归档）、`sitemap.xml`、`robots.txt`、`feed.xml`。
- 首页与静态页接入 Busuanzi（总访问/访客），页脚展示计数；首页顶栏/侧栏有“周报”入口与 RSS。
- 周报参数独立保存在根目录 `weekly_config.json`（时区、回看天数、精选总数/每组上限、事件开关与数量）；每期快照在 `archive/weeklies.json` 持久化（保留 26 期）。数据入口 `data/weekly.json`、`data/weekly/index.json`、`data/weekly/<week_id>.json`。
- 测试：`tests/test_publisher_extras.py`；当前套件 17 项。

### 周报与访问统计最终布局（2026-12-18 更新，优先于上文旧描述）

- 周报不再作为独立页面：现在内嵌在原站点 SPA 的 `#/weekly` 路由（可在 `#/weekly/<week_id>` 直达某一期）；`weekly/index.html` 仅保留一个跳转到 `#/weekly` 的兼容重定向；sitemap 不再包含旧周报静态页。
- 导航位置：AI4S 的“每周周报”位于“我的”分组之外、紧接“每日简报”下方；临床没有每日简报，放在“热点聚合”下方。首页顶栏“周报”快捷入口指向 `#/weekly`。
- 周报页含历史查询下拉框（读取 `data/weekly/index.json` 与 `data/weekly/<week_id>.json`），可切换往期；保留统计、分组精选卡片、多来源事件与归档数据（`archive/weeklies.json`）。
- 访问统计移到侧栏“自动更新中/持续追踪”卡片正上方（原页脚计数已移除）：全站访客（Busuanzi `site_uv`）、今日访客（Abacus 公共计数 API，按北京时间日期，以浏览器本地日标记每日计一次，属于每日独立浏览器近似）、总访问（Busuanzi `site_pv`）；数字自动千分位格式化并隐藏占位符。
- 本地 Chromium 验证：两站 `#/weekly` 渲染精选卡片，历史下拉切换到 `2026-W50` 后 URL 变为 `#/weekly/2026-W50` 且内容更新；访问统计面板位于自动更新卡片上方（临床 panelBottom=868 < autoTop=878；AI4S 833 < 843）；临床实测三项数值 8,449,625 / 3 / 11,329,731（随访问实时变化），AI4S 今日访客与全站/总访问脚本均正常加载；无 JS 错误。

### 跨周收录与归档修正（v2 归档状态）

- **收录周归属唯一**：每个条目只按首次采集时间 `first_seen_at` 归周；只有缺少 `first_seen_at` 的历史记录才退回 `published_at`。有效 `first_seen_at` 在另一周时不会再用 `published_at` 重复归入本周，解决“上周收录、本周发表/更新”在两周重复计数或跨周漂移。
- **周内累计池**：`archive/weeklies.json` 升级为 `weekly-archive-v2`，保存当前周的 `seen_ids` 与累计候选池 `pool`。同一周后续刷新会把新收录条目并入池中；即使某条记录从当前抓取窗口消失，周报仍保留它；`new_items` 使用本周累计去重收录数，不再因快照轮换缩小。
- **周界冻结与重置**：进入新一周后，上一周报告保持不变；累计池与 `seen_ids` 重置，只接收新一周首次收录的条目；没有任何新收录时周报为空，不再把上周记录借来充当本周候选。
- **事件周界过滤**：本周多来源事件只收录 `first_at/latest_at` 落在本北京时间周窗口内的事件，周一预热时不会把上周热点事件带入新周周报。
- **旧归档迁移**：现有 v1 归档（只有 reports）会以当周已精选条目和原 `new_items` 基线初始化，再并入当前条目，不丢失历史快照；后续保存为 v2。
- 测试：`tests/test_publisher_extras.py` 新增跨周用例（W51/W52、首次采集与发表日期跨周、同周条目消失后再收录、周切换归档冻结、事件周界、旧归档迁移）。当前套件 clinical 20 项 / AI4S 38 项全部通过。

### 采集稳定性与库存连续性（2026-12-20 事故修复）

- **根因**：2026-12-19T20:40–20:51Z，GitHub Actions 访问本站已发布 `data/items.json` 时返回非 200/非列表；旧代码只把线上快照作为 carry-forward，且对非 OK 响应没有告警，导致一次刷新只带上当次部分源记录（临床 717→161、AI4S 814→377）并覆盖了线上快照；后续只能从较小快照慢慢恢复。
- **持久库存快照**：新增 `state/inventory-snapshot.json.gz`（确定性 gzip，CI 随 state 提交，已强制 `git add -f`）。每次刷新优先从该本地仓库快照 carry-forward，线上快照仅作为增量；刷新成功发布后原子更新该文件。不再依赖 Pages 在线可用性。
- **收缩护栏**：若新快照相对持久快照少于 85%（且旧库存≥20 条），刷新在发布前直接失败退出，不覆盖线上页面/状态，等待人工或下次重试；线上快照响应非 200/非 list 时会打印明确告警。
- **恢复**：临床从事故前 Pages artifact（717 条全量）合并当前线上/历史 QA 恢复至 723 条；AI4S 从历史 QA 全量记录、当前线上记录、`research_history`/`seen` 的 first_seen 元数据恢复并重建至 809 条（原 412 条）。恢复快照已写入两仓库 `state/inventory-snapshot.json.gz`。
- **采集源修复**：AI4S RSS 适配器改为浏览器 UA + 显式 RSS/Atom `Accept`，已恢复 Ars Technica、NVIDIA Blog、The Scientist（线上均 status=ok）；Harvard HMS 本地直连可解析，但 GitHub runner 仍收到反爬/挑战内容报 ParseError，已从两站 catalog 移除；同时移除无效的 arXiv `q-bio.BR` 分类源与返回 406 的 eLife RSS 源（论文仍由 PubMed/Europe PMC/OpenAlex 覆盖）。旧 quarantine 已清理，修复源已重新探测。
- **测试**：新增 `tests/test_inventory_snapshot.py`（压缩快照确定性读写、损坏回退、收缩护栏阈值）；两站全量单测通过（clinical 22 项 / AI4S 40 项）。
- **保留策略说明**：AI4S 页面的“在库记录”是滚动活跃窗口（快照上限 900，论文/预印本 75 天、试验 180 天、仓库 3650 天，经过准入过滤），`archive/research_history.json` 是更长期的全量目录；临床窗口为 240 天。此次修复后正常滚动淘汰仍会缓慢发生，但不会因抓取/carry 失败再次断崖式掉库。

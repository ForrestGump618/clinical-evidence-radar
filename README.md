# 临床证据雷达 · Clinical Evidence Radar

追踪关键临床试验结果与权威机构最新临床指南的独立静态站点，部署为博客子页面：

https://forrestgump618.github.io/clinical-evidence-radar/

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

## 大规模信源与热点聚合（2026-12-17）

- 信源目录扩展到 **303 个来源定义**：原有临床试验/指南/监管/药企/技术博客/微信公众号核心采集器，加上 291 个开放期刊、预印本与医疗资讯 RSS/Atom 源（MDPI、Frontiers、Nature Portfolio、PLOS、The Lancet、NEJM、BMJ、eLife、arXiv 分类、Medical Xpress、STAT News、ScienceDaily 等）。
- 开放期刊目录按 **2 小时节奏交错轮询**，避免每次运行同时请求数百个源；新增「期刊研究 / 预印本研究」类型，只保留临床研究相关的最新摘要，并进入同一套 AI 证据评估队列。
- 新增 `data/hot.json` 与「热点聚合」页面：跨期刊、预印本、药企、监管、产业媒体等渠道合并同一事件。算法借鉴 AIHOT 开源引擎（MIT）：48 小时窗口、24 小时半衰期、`heat = Σ 0.5^(age_hours/24)`、每个独立来源/账号最多计一次、至少两个独立来源参与；提供新事件/快速升温/升温中徽章与 6 小时趋势。
- 归组为确定性本地算法（共享 DOI/PMID/NCT/arXiv 标识或题名显著词相似度），不依赖模型、向量库或付费抓取；详细方法见站点「热点聚合」页与 `ce/hotscore.py`。

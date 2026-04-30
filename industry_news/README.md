# industry_news

围绕一个行业（默认 = 石油化工）从一手公开渠道自动抓取**新闻、政策、披露、价格**的 Python 子项目。结果统一落到 SQLite，可被主项目（Node 后端）或外部 LLM agent 直接消费。

## 一手信息源

| Fetcher          | 源                          | 类型      | 说明 |
|------------------|----------------------------|-----------|------|
| `eia`            | EIA Open Data v2           | REST/JSON | 美能源署：原油/汽油/天然气库存、价格、加工量 |
| `fred`           | FRED (St. Louis Fed)       | REST/JSON | WTI/Brent、PPI 工业化学品、炼厂 PPI |
| `worldbank`      | World Bank Pink Sheet      | REST/JSON | 月度大宗商品价格指数 |
| `stats_cn`       | 国家统计局 data.stats.gov.cn | REST/JSON | PPI、原油/天然气产量、化工/炼焦工业当月值 |
| `cninfo`         | 巨潮资讯网                   | 内部 JSON | A 股 / 港股 全部公告（含 PDF URL） |
| `sec_edgar`      | SEC EDGAR full-text search | REST/JSON | 美股 10-K / 10-Q / 8-K 全文搜索 |
| `akshare`        | AKShare (open-source lib)  | Python    | 期货行情、东方财富新闻、宏观聚合 |
| `opec`           | OPEC 月度报告页              | HTML      | MOMR PDF 下载链接 |
| `cpcif`          | 中国石油和化学工业联合会      | HTML      | 行业要闻、政策法规 |
| `sci99`          | 生意社 100ppi.com           | RSS       | 化工/能源现货价 |
| `rss`            | OPEC / Reuters / EIA / NEA / 中石化 | RSS | 实时快讯（关键词过滤） |
| `gdelt`          | GDELT 2.0 ArtList API      | REST/JSON | 全球新闻事件流（地缘风险/事故） |

每个 fetcher 都是独立的，单源失败不影响其他。

## 安装

```bash
cd industry_news
pip install -r requirements.txt
cp .env.example .env       # 填入 EIA / FRED 的免费 API key
```

最小可运行集合（不需要任何 API key）：`worldbank`, `stats_cn`, `cninfo`, `akshare`, `opec`, `cpcif`, `sci99`, `rss`, `gdelt`。

## 用法

```bash
# 进入仓库根目录，让 Python 能识别 industry_news 包
cd /path/to/Trading-as-HotMoney

# 列出所有 fetcher
python -m industry_news.run_once --list-sources

# 跑一次全部源，写到默认 industry_news.db
python -m industry_news.run_once

# 只跑指定源
python -m industry_news.run_once --only eia,fred,cninfo

# 跳过某些源
python -m industry_news.run_once --skip gdelt,sec_edgar

# 跑完导出最新新闻为 JSON
python -m industry_news.run_once --export latest_news.json

# 后台周期运行（每 60 分钟）
python -m industry_news.schedule --industry petrochemical --interval-minutes 60
```

## 数据存储

SQLite 双表（schema 见 `storage.py`）：

```
news_items   (id, source, industry, title, url, published_at, summary, content, ...)
data_series  (id, source, industry, series_id, series_name, date, value, unit, ...)
```

读取示例：

```python
from industry_news import Storage
db = Storage("industry_news.db")
for row in db.latest_news(industry="petrochemical", limit=20):
    print(row["published_at"], row["source"], row["title"])
```

也可以直接用 sqlite3 CLI 查询，或者从 Node 后端通过 `better-sqlite3` 读同一份 db。

## 切换 / 新增行业

在 `config.py` 里复制 `PETROCHEMICAL` 这个 `IndustryProfile`，改名字、关键词、API series ID、股票代码、HS code、RSS 列表，然后注册到 `PROFILES`。运行时 `--industry <name>` 即可切换。

需要补充其他**一手源**时，只需：

1. 在 `fetchers/` 下新建一个 `xxx.py`，继承 `BaseFetcher`，实现 `fetch()` 产出 `NewsItem` / `DataPoint`。
2. 在 `fetchers/__init__.py` 的 `ALL_FETCHERS` 里加入。

## 设计要点

- **统一 schema**：所有源 → `NewsItem`（定性） + `DataPoint`（定量）两种。
- **去重**：`id = sha1(source + url + published_at)[:32]` 作为主键，重复抓不会膨胀库。
- **失败隔离**：`BaseFetcher.safe_fetch()` 捕获异常，单源挂了其他照跑。
- **礼貌**：所有 HTTP 调用走 `utils.http_get/http_post`，统一 User-Agent + 重试 + 限流。
- **关键词过滤**：聚合源（RSS、GDELT）用 `profile.all_keywords` 做行业相关性过滤，避免噪声入库。
- **可选依赖**：`akshare` / `feedparser` / `bs4` 缺失时，对应 fetcher 自动跳过而不是崩溃。

## 合规与边界

- 每个 fetcher 注释里写明了源链接和 API 文档。
- 仅访问公开数据，遵守对方站点的 robots / 服务条款。
- SEC 要求 User-Agent 带联系邮箱（`SEC_USER_AGENT`）。
- 国家统计局 / CPCIF / 生意社 等 HTML 抓取站点的页面结构可能随时改版；如果发现 `[xxx] failed` 日志变多，把对应文件里的选择器更新即可。

## 与主项目集成

- 写到同一份仓库下，db 路径默认 `industry_news.db`，可被 `server.js` 通过 `better-sqlite3` 直接读取。
- 适合用作 `aiService.js` 的检索增强 / 行情背景输入。

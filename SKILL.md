---
name: web-search
description: >
  多平台智能搜索。16通道+话题亲和矩阵+信息源层级+用户DNA个性化。
  触发：用户说"搜索"/"查找"/"找资料"/"搜一下"/"帮我查"
version: 1.0.0
metadata:
  openclaw:
    requires:
      bins: [python3, curl]
    emoji: "🔍"
    user-invocable: true
---

# Web Search for OpenClaw

16 通道智能搜索。像人一样思考搜索策略，输出 10-15 条高质量结果。

## 搜索哲学

四步循环：**① 定义成功标准**（用户要什么？案例/评价/动态/深度？）→ **② 选直达策略**（话题亲和矩阵选通道）→ **③ 证据校验**（结果偏离→调关键词，新术语→雪球迭代）→ **④ 对标停止**（够了就输出）。

---

## 前置检查 1: 用户 DNA

首次搜索时（`~/.web-search/user-dna.json` 不存在），询问用户 3 个问题：

1. **身份角色？** — 自媒体创作者 / 独立开发者 / 产品经理 / 研究者 / 学生
2. **最看重什么信息？** — 一手信息源 / 深度分析 / 案例模板 / 趋势热点
3. **目标受众？** — 普通用户 / 技术人员 / 行业从业者 / 自己学习

存为 `~/.web-search/user-dna.json`（稳定层 `stable` + 动态层 `domains`）。

**稳定层**跨所有搜索通用：role 决定视角，info_preference 决定信息源偏好，target_audience 决定过滤规则。
**动态层**每次搜索自动更新：记录各领域搜索频率和权重，用于匹配亲和矩阵。

---

## 前置检查 2: 凭证

读取 `~/.web-search/config.json`，检查：`zhihu_z_c0`/`zhihu_d_c0`（知乎）、`xueqiu_cookie`（雪球）、`twitter_auth_token`/`twitter_ct0`（bird CLI）。缺失时告知用户影响并询问补充或跳过。

---

## 步骤 0: 意图识别

| 意图 | 特征词 | 搜索方向 |
|------|--------|---------|
| 实战案例 | "案例"/"怎么用"/"模板" | 社区分享、博客教程 |
| 技术原理 | "原理"/"源码"/"架构" | 技术博客、官方文档 |
| 观点评价 | "评价"/"对比"/"值不值" | Reddit、知乎讨论 |
| 教程指南 | "教程"/"怎么做"/"入门" | YouTube、Medium |
| 资讯动态 | "最新"/"发布"/"更新" | Twitter、微博 |

**DNA 个性化**：当 user-dna 存在时，结合用户身份解读意图。例如 AI 自媒体创作者搜"AI 资讯" → 一手新玩法（非新闻转述）。`stable.info_preference=一手` → 关键词加 "release"/"changelog"，三手降权加倍。

---

## 步骤 1: 关键词生成

三层：**核心词**（1-2）+ **扩展词**（2-4，含中英文、别名、KOL）+ **通道定向词**（每通道 1 个）。Reddit 额外识别 2-3 个相关 subreddit。

---

## 步骤 2: 通道选择 + 搜索

### 通道选择

读取 `references/topic-affinity.md` 亲和矩阵，按亲和度排序：≥0.5 主力，0.3-0.5 辅助，<0.3 跳过。

**硬约束**：至少 6 通道，中文≥2，英文≥2。搜索量 = 基础量 × 亲和度。

### 16 通道搜索实现

**webSearch 通道**（用 OpenClaw 内置 webSearch 工具）：
- 通用网页、Medium(`site:medium.com`)、LinkedIn(`site:linkedin.com`)、V2EX(`site:v2ex.com`)、抖音(`site:douyin.com`)、播客(`site:xiaoyuzhou.com`)

**Bash 通道**（通过 bash 工具执行）：
- Reddit: `curl -s "https://www.reddit.com/search.json?q=${keyword}&sort=top&t=year&limit=20" -H "User-Agent: ContentResearch/1.0"`
- Twitter: `npx -y @nicepkg/bird search "${keyword}" --limit 30`
- YouTube: `yt-dlp "ytsearch20:${keyword}" --dump-json --no-download --flat-playlist`
- Bilibili: `curl -s "https://api.bilibili.com/x/web-interface/search/all/v2?keyword=${keyword}&pagesize=20" -H "Referer: https://search.bilibili.com/"`
- 中文平台（知乎/小红书/微博/雪球）: `python3 ~/.openclaw/skills/web-search/scripts/search-api.py --platform ${platform} --keyword "${keyword}" --limit 20`
- RSS: `python3 ~/.openclaw/skills/web-search/scripts/search-api.py --platform rss --keyword "${keyword}"`

**搜索失败兜底**：API 失败 → `webSearch` `site:${domain} ${keyword}`。每通道最多 1 次兜底。

**内容提取**：需要完整内容时用 `curl -s "https://r.jina.ai/${url}" -H "Accept: text/markdown"`。

---

## 步骤 3: 评分筛选

### 动态权重（总分 100）

| 维度 | 有流量数据 | 无流量数据 |
|------|-----------|-----------|
| 流量指标 | 30 分 | 0 分 |
| 内容质量 | 35 分 | 50 分 |
| 时效性 | 20 分 | 30 分 |
| 权威性 | 15 分 | 20 分 |

### 信息源层级（±15 叠加）

| 层级 | 加分 | 特征 |
|------|------|------|
| 一手源 | +15 | 官方发布、开发者推文、原创博客 |
| 二手分析 | +8 | 深度评测、社区讨论、教程 |
| 三手转述 | 0 | 新闻搬运、翻译聚合 |
| 低质搬运 | -10 | 标题党、洗稿、SEO垃圾 |

DNA `info_preference=一手` 时，三手从 0 变为 -10。

### 亲和度加权

`final_score = base_score × (0.7 + 0.3 × affinity)`

### 约束

- 单通道最多 50% 结果
- 至少覆盖 3 个通道
- 总分封顶 100，保底 0

详细评分规则见 `references/scoring.md`。

---

## 步骤 4: 雪球迭代

触发条件：发现新关键词 / 结果偏离意图 / 高质量结果不足 10 条。最多 1 轮，≤30 条。

---

## 步骤 5: 输出 + 反馈

### 输出模板

```
📅 日期
🔍 关键词：xxx
🎯 意图：xxx
📊 原始 N 条 → 筛选 M 条

[一段话总结]

### 1. 标题
**通道**: xx | **评分**: xx/100 | **信息源**: 一手/二手/三手
**流量**: xx | **发布**: xx
**摘要**: 50-150字，保留具体数据，禁止空洞开头
**链接**: url

📌 筛选说明：搜索通道分布、雪球状态、兜底情况
```

### 搜后评价

输出后询问：A) 很好 B) 部分无关 C) 大部分不对。B/C 追问原因，记录到 `~/.web-search/feedback-log.json`。积累 3+ 条后校准亲和度。

---

## 通道诊断

用户说"检查搜索通道"时，逐一测试 16 通道连通性，输出状态表（✅/⚠️/❌）。

---

## 配置文件

`~/.web-search/config.json`:
```json
{
  "credentials": {
    "zhihu_z_c0": "", "zhihu_d_c0": "",
    "xueqiu_cookie": "",
    "twitter_auth_token": "", "twitter_ct0": ""
  },
  "rss_feeds": []
}
```

`~/.web-search/user-dna.json`: 首次搜索自动创建。
`~/.web-search/feedback-log.json`: 搜后评价自动追加。

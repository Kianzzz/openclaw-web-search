# 多级内容提取（Fetch 降级策略）

> 当需要抓取搜索结果的完整内容时，按以下层级依次尝试。

---

## 降级层级总览

| 层级 | 方式 | 延迟 | 成功率 | 默认使用 |
|------|------|------|--------|---------|
| Tier 1 | r.jina.ai (Markdown) | 低 | ~85% | 是 |
| Tier 2 | curl + UA 轮换 | 中 | ~60% | 仅高价值 |
| Tier 3 | Wayback Machine | 高 | ~40% | 仅高价值 |

**默认到 Tier 1 即停**。Tier 2/3 仅对评分 ≥ 80 的高价值内容使用——因为额外抓取成本高，只值得对高质量内容投入。

---

## Tier 1: r.jina.ai

Jina Reader 免费网页转 Markdown 服务。

```bash
curl -s "https://r.jina.ai/${target_url}" -H "Accept: text/markdown"
```

**优点**: 输出干净 Markdown，自动去广告和导航，支持 JS 渲染
**限制**: 部分网站阻止 Jina UA，不支持登录页面

---

## Tier 2: curl + UA 轮换

当目标站点有基础反爬时，用不同 User-Agent 尝试。

```bash
# Chrome UA
curl -sL "$URL" \
  -H "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0.0.0" \
  -H "Accept: text/html" \
  -H "Accept-Language: en-US,en;q=0.9,zh-CN;q=0.8" \
  --max-time 15
```

**可用 UA**: Chrome / Firefox / Safari（轮换使用）
**限制**: 无法绕过 Cloudflare 等高级反爬，无法处理 JS 渲染页面

---

## Tier 3: Wayback Machine

原始页面已下线或被封锁时，查历史快照。

```bash
curl -s "https://archive.org/wayback/available?url=${TARGET_URL}" | python3 -c "
import sys, json
data = json.load(sys.stdin)
snapshot = data.get('archived_snapshots', {}).get('closest', {})
if snapshot.get('available'):
    print(snapshot['url'])
else:
    print('NO_ARCHIVE')
"
```

如果有存档，用 Tier 1 (jina) 抓取存档 URL。

**限制**: 存档可能不是最新版本，不是所有页面都有存档。

---

## 降级决策流程

```
需要完整内容
  │
  ├─ Tier 1: curl r.jina.ai/${url}
  │    ├─ 成功 → 返回 Markdown
  │    └─ 失败 → 检查评分
  │         ├─ 评分 < 80 → 跳过，保留元信息
  │         └─ 评分 ≥ 80 ↓
  │
  ├─ Tier 2: curl + Chrome UA
  │    ├─ 成功 → 返回 HTML（需提取正文）
  │    └─ 失败 ↓
  │
  └─ Tier 3: Wayback Machine
       ├─ 有存档 → 用 jina 抓存档
       └─ 无存档 → 标记"内容不可获取"
```

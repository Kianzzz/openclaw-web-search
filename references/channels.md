# 16 通道搜索实现参考

> 本文件包含所有 16 个通道的完整实现细节。搜索执行时按需查阅对应通道段落。

---

## 1. Reddit

| 属性 | 值 |
|------|---|
| 搜索方式 | API (JSON) |
| 凭证 | 无 |
| 流量指标 | score (upvotes), comments |
| 兜底 | `webSearch` `site:reddit.com` |

### 搜索实现

**全站搜索**:
```bash
curl -s "https://www.reddit.com/search.json?q=${keyword}&sort=top&t=year&limit=15" -H "User-Agent: ContentResearch/1.0"
```

**定向 subreddit 搜索**（步骤 1 识别 2-3 个相关 subreddit 时）:
```bash
curl -s "https://www.reddit.com/r/${subreddit}/search.json?q=${keyword}&sort=top&t=year&limit=10&restrict_sr=on" -H "User-Agent: ContentResearch/1.0"
```

合并去重（按 URL），合计 ≤ 30 条。

### 结果字段
title, selftext(前500字), score, num_comments, permalink, created_utc, subreddit

### 评分阈值
| 高(30) | 中高(23) | 中(15) | 低(8) |
|--------|----------|--------|-------|
| score≥100 | 50-100 | 10-50 | <10 |

### 已知问题
- 必须设 User-Agent，否则返回 403
- API 频率限制约 60 次/分钟，密集搜索触发 429
- 中文内容极少，主要用于英文技术话题
- 部分地区 IP 受限需代理

---

## 2. Twitter/X

| 属性 | 值 |
|------|---|
| 搜索方式 | bird CLI (主) / webSearch (备) |
| 凭证 | `twitter_auth_token` + `twitter_ct0` |
| 流量指标 | likes + retweets |
| 兜底 | `webSearch` `site:twitter.com OR site:x.com` |

### 搜索实现

**主方式 (bird CLI, 零费用)**:
```bash
npx -y @nicepkg/bird search "${keyword}" --limit 30
```
首次 npx 自动下载约 5 秒。返回 title, text, url, author, likes, retweets, date。

**备方式 (webSearch)**:
```
webSearch "site:twitter.com OR site:x.com ${keyword}"
```

### 决策树
```
bird CLI 可用 + cookies 配置? → bird (有 engagement)
cookies 缺失? → webSearch site:twitter.com (无 engagement)
```

### 评分阈值
| 高(30) | 中高(23) | 中(15) | 低(8) |
|--------|----------|--------|-------|
| likes+retweets≥500 | 100-500 | 20-100 | <20 |

bird 无 engagement 时走「无流量数据」权重。

### 已知问题
- bird cookies 有效期不固定，过期需重新获取
- 内容碎片化，适合发现线索而非获取深度内容
- 部分推文需登录才能看完整内容

---

## 3. Medium

| 属性 | 值 |
|------|---|
| 搜索方式 | webSearch (site:medium.com) |
| 凭证 | 无 |
| 流量指标 | 无 (DuckDuckGo 不返回 claps) |
| 兜底 | 不适用 |

### 搜索实现
```
webSearch "site:medium.com ${keyword}"
```

### 评分阈值
通常走「无流量数据」权重（质量50 + 时效30 + 权威20）。

### 已知问题
- 付费墙限制部分文章完整阅读
- 英文为主，中文内容极少

---

## 4. YouTube

| 属性 | 值 |
|------|---|
| 搜索方式 | yt-dlp CLI |
| 凭证 | 无 |
| 流量指标 | view_count |
| 兜底 | `webSearch` `site:youtube.com` |

### 搜索实现
```bash
yt-dlp "ytsearch20:${keyword}" --dump-json --no-download --flat-playlist
```

### 结果字段
title, url/webpage_url, channel/uploader, view_count, duration

### 评分阈值
| 高(30) | 中高(23) | 中(15) | 低(8) |
|--------|----------|--------|-------|
| views≥10k | 5k-10k | 1k-5k | <1k |

### 已知问题
- 搜索速度较慢（10-15 秒）
- `--flat-playlist` 模式下 view_count 可能为 0
- 视频内容无法快速浏览文字

---

## 5. 知乎

| 属性 | 值 |
|------|---|
| 搜索方式 | API (Cookie 认证) |
| 凭证 | `zhihu_z_c0` + `zhihu_d_c0` (~3月有效) |
| 流量指标 | voteup_count |
| 兜底 | `webSearch` `site:zhihu.com` |

### 搜索实现
```bash
python3 ~/.openclaw/skills/web-search/scripts/search-api.py --platform zhihu --keyword "${keyword}" --limit 20
```

### 结果字段
title, url, author, content(前500字), traffic(voteup_count), date, platform

### 评分阈值
| 高(30) | 中高(23) | 中(15) | 低(8) |
|--------|----------|--------|-------|
| 赞同≥500 | 100-500 | 20-100 | <20 |

### 已知问题
- Cookie 约 3 月过期，过期后 API 返回 401
- 营销号内容较多，需依赖评分过滤
- 中文效果好，英文几乎没有

---

## 6. 小红书

| 属性 | 值 |
|------|---|
| 搜索方式 | webSearch (site:xiaohongshu.com) |
| 凭证 | 无 (服务器端无 MCP 服务) |
| 流量指标 | 无 |
| 兜底 | 不适用 |

### 搜索实现
```
webSearch "site:xiaohongshu.com ${keyword}"
```

> 注：Claude Code 版通过本地 MCP 服务搜索并获取 likes/collections 流量数据。OpenClaw 服务器端无此服务，走 webSearch 兜底，无流量指标。

### 评分阈值
走「无流量数据」权重。

### 已知问题
- 内容偏生活化和感性表达，技术深度有限
- webSearch 模式无法获取点赞/收藏数据

---

## 7. Bilibili

| 属性 | 值 |
|------|---|
| 搜索方式 | API (Web 接口) |
| 凭证 | 无 |
| 流量指标 | play (播放量) |
| 兜底 | `webSearch` `site:bilibili.com` |

### 搜索实现
```bash
curl -s "https://api.bilibili.com/x/web-interface/search/all/v2?keyword=${keyword}&pagesize=20&search_type=video" \
  -H "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)" \
  -H "Referer: https://search.bilibili.com/"
```

也可用 search-api.py:
```bash
python3 ~/.openclaw/skills/web-search/scripts/search-api.py --platform bilibili --keyword "${keyword}" --limit 20
```

### 结果字段
title(需去HTML标签), arcurl, author, play, video_review, favorites, duration, pubdate, description

### 评分阈值
| 高(30) | 中高(23) | 中(15) | 低(8) |
|--------|----------|--------|-------|
| play≥50k | 10k-50k | 2k-10k | <2k |

### 已知问题
- API 返回 title 含 `<em>` 标签需清除
- `yt-dlp bilisearch` 当前返回 412，不推荐
- 中文视频为主，适合中文教程和科普搜索

---

## 8. 微博

| 属性 | 值 |
|------|---|
| 搜索方式 | 移动端 API (访客 Cookie 自动生成) |
| 凭证 | 轻量认证（自动，无需用户操作） |
| 流量指标 | reposts + attitudes |
| 兜底 | `webSearch` `site:weibo.com` |

### 搜索实现
```bash
python3 ~/.openclaw/skills/web-search/scripts/search-api.py --platform weibo --keyword "${keyword}" --limit 20
```

### 结果字段
title(text前80字), url, author, content(text前500字), traffic(reposts+attitudes), date(created_at)

### 评分阈值
| 高(30) | 中高(23) | 中(15) | 低(8) |
|--------|----------|--------|-------|
| reposts+attitudes≥1000 | 200-1000 | 50-200 | <50 |

### 已知问题
- 移动端 API 可能被访客系统拦截（302 redirect）
- text 含 HTML 标签需清理
- 碎片化严重，信息密度低
- 搜索结果混杂广告/推广

---

## 9. V2EX

| 属性 | 值 |
|------|---|
| 搜索方式 | webSearch (site:v2ex.com) |
| 凭证 | 无 |
| 流量指标 | 无 (webSearch 无法获取 replies) |
| 兜底 | 不适用 |

### 搜索实现
```
webSearch "site:v2ex.com ${keyword}"
```

### 已知问题
- V2 API 需付费 token，不使用
- V1 API 无搜索功能（只能获取热帖）
- 搜索完全依赖 webSearch
- 社区偏程序员，适合技术讨论和工具评测

---

## 10. 雪球

| 属性 | 值 |
|------|---|
| 搜索方式 | API (Cookie 认证) |
| 凭证 | `xueqiu_cookie` (~1月有效) |
| 流量指标 | reply_count + retweet_count |
| 兜底 | `webSearch` `site:xueqiu.com` |

### 搜索实现
```bash
python3 ~/.openclaw/skills/web-search/scripts/search-api.py --platform xueqiu --keyword "${keyword}" --limit 20
```

### 评分阈值
| 高(30) | 中高(23) | 中(15) | 低(8) |
|--------|----------|--------|-------|
| reply+retweet≥200 | 50-200 | 10-50 | <10 |

### 已知问题
- 必须有 xq_a_token Cookie，否则空结果
- Cookie 有效期仅约 1 个月
- 内容以金融/投资为主，泛话题效果差
- created_at 是毫秒时间戳，需 /1000

---

## 11. LinkedIn

| 属性 | 值 |
|------|---|
| 搜索方式 | webSearch (site:linkedin.com) |
| 凭证 | 无 |
| 流量指标 | 无 |

### 搜索实现
```
webSearch "site:linkedin.com ${keyword}"
```
文章: `site:linkedin.com/pulse "${keyword}"`
讨论: `site:linkedin.com/posts "${keyword}"`

### 已知问题
- 反爬极严格，Fetch 提取完整内容几乎总失败
- 未登录只能看有限内容
- 适合发现线索（标题+摘要），不适合完整内容

---

## 12. 抖音

| 属性 | 值 |
|------|---|
| 搜索方式 | webSearch (site:douyin.com) |
| 凭证 | 无 |
| 流量指标 | 无 |

### 搜索实现
```
webSearch "site:douyin.com ${keyword}"
```

### 已知问题
- 视频优先，WebSearch 文字信息有限
- 落地页需 App 或登录
- Fetch 几乎总失败（SPA + 反爬）

---

## 13. RSS/Atom

| 属性 | 值 |
|------|---|
| 搜索方式 | feedparser (本地解析) |
| 凭证 | 无 (需在 config 配置 rss_feeds) |
| 流量指标 | 无 |

### 搜索实现
```bash
python3 ~/.openclaw/skills/web-search/scripts/search-api.py --platform rss --keyword "${keyword}"
```

### 结果字段
title, url, author(source), content(summary前500字), date(published)

### 已知问题
- 需 `pip3 install feedparser`
- 需用户配置 rss_feeds 列表
- 搜索是本地关键词匹配，不如搜索引擎智能
- 未配置 rss_feeds 时此通道不参与搜索

---

## 14. 微信公众号

| 属性 | 值 |
|------|---|
| 搜索方式 | webSearch (site:mp.weixin.qq.com) |
| 凭证 | 无 |
| 流量指标 | 无 |

### 搜索实现
```
webSearch "site:mp.weixin.qq.com ${keyword}"
```

### 已知问题
- 微信文章 URL 有时效限制，过期可能无法访问
- webSearch 覆盖面有限
- 搜索质量远不如 Claude Code 版（后者可调用 wechat-extractor）

---

## 15. 播客/小宇宙

| 属性 | 值 |
|------|---|
| 搜索方式 | webSearch (site:xiaoyuzhou.com) |
| 凭证 | 无 |
| 流量指标 | 无 |

### 搜索实现
```
webSearch "site:xiaoyuzhou.com ${keyword}"
```

### 已知问题
- 播客是音频，WebSearch 只获取标题和文字描述
- 内容深度依赖 shownotes 质量
- 适合发现话题线索

---

## 16. 通用网页

| 属性 | 值 |
|------|---|
| 搜索方式 | webSearch (OpenClaw 内置) |
| 凭证 | 无 |
| 流量指标 | 无 |

### 搜索实现
```
webSearch "${keyword}"
webSearch "${keyword} tutorial"
webSearch "${keyword} 教程 实战"
```

用 2-3 组不同关键词搜索，覆盖博客、文档站、Gist、论坛。

### 已知问题
- 无流量指标
- 质量参差，优先用于补充而非替代 API 平台

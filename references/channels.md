# 16 通道搜索实现参考

## webSearch 通道（OpenClaw 内置）

直接用 `webSearch` 工具，支持 `site:` 限定：

| 通道 | 搜索词格式 |
|------|-----------|
| 通用网页 | `${keyword}` / `${keyword} tutorial` / `${keyword} 教程` |
| Medium | `site:medium.com ${keyword}` |
| LinkedIn | `site:linkedin.com ${keyword}` |
| V2EX | `site:v2ex.com ${keyword}` |
| 抖音 | `site:douyin.com ${keyword}` |
| 播客 | `site:xiaoyuzhou.com ${keyword}` |

## Bash API 通道

### Reddit
```bash
curl -s "https://www.reddit.com/search.json?q=${keyword}&sort=top&t=year&limit=20" \
  -H "User-Agent: ContentResearch/1.0"
```
返回: title, selftext, score, num_comments, permalink, created_utc, subreddit

### Twitter (bird CLI)
```bash
npx -y @nicepkg/bird search "${keyword}" --limit 30
```
需要: `twitter_auth_token` + `twitter_ct0` cookies。首次 npx 下载约 5 秒。

### YouTube
```bash
yt-dlp "ytsearch20:${keyword}" --dump-json --no-download --flat-playlist
```
返回: title, url, channel, view_count, duration

### Bilibili
```bash
curl -s "https://api.bilibili.com/x/web-interface/search/all/v2?keyword=${keyword}&pagesize=20" \
  -H "User-Agent: Mozilla/5.0" -H "Referer: https://search.bilibili.com/"
```
返回: title, arcurl, author, play, video_review, favorites

## Python API 通道（search-api.py）

```bash
python3 ~/.openclaw/skills/web-search/scripts/search-api.py \
  --platform ${platform} --keyword "${keyword}" --limit 20 \
  --config ~/.web-search/config.json
```

| 平台 | 凭证 | 流量字段 |
|------|------|---------|
| zhihu | z_c0 + d_c0 cookie | voteup_count |
| weibo | 自动访客cookie | reposts + attitudes |
| bilibili | 无需 | play |
| xueqiu | xueqiu_cookie | reply + retweet |
| rss | 无需（需配置 rss_feeds） | 无 |

## 兜底策略

任何 API 通道失败 → `webSearch` `site:${domain} ${keyword}`

| 通道 | 兜底域名 |
|------|---------|
| 知乎 | zhihu.com |
| Reddit | reddit.com |
| Twitter | twitter.com OR x.com |
| YouTube | youtube.com |
| Bilibili | bilibili.com |
| 微博 | weibo.com |
| 雪球 | xueqiu.com |
| 小红书 | xiaohongshu.com |

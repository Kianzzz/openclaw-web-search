# Web Search for OpenClaw

OpenClaw 专用多平台智能搜索技能。16 通道 + 话题亲和矩阵 + 信息源层级 + 用户 DNA 个性化。

## 安装

```bash
# 方式 1: 从 GitHub 安装
git clone https://github.com/Kianzzz/openclaw-web-search.git ~/.openclaw/skills/web-search

# 方式 2: 手动复制
scp -r web-search/ root@your-server:~/.openclaw/skills/web-search/
```

### 服务器依赖

```bash
# Node.js (bird CLI for Twitter)
curl -fsSL https://deb.nodesource.com/setup_22.x | bash - && apt-get install -y nodejs

# yt-dlp (YouTube/Bilibili)
pip3 install yt-dlp

# feedparser (RSS)
pip3 install feedparser

# requests (中文平台 API)
pip3 install requests

# Tavily (可选，增强内容提取)
clawhub install goktugcy/tavily-web-search-for-openclaw
```

### 配置

```bash
mkdir -p ~/.web-search
cat > ~/.web-search/config.json << 'EOF'
{
  "credentials": {
    "zhihu_z_c0": "",
    "zhihu_d_c0": "",
    "xueqiu_cookie": "",
    "twitter_auth_token": "",
    "twitter_ct0": ""
  },
  "rss_feeds": []
}
EOF
```

## 使用

通过 Feishu 对话触发：
- "搜索 AI Agent 最新动态"
- "帮我找 Claude Code 使用案例"
- `/web-search AI 提示词技巧`

## 文件结构

```
web-search/
├── SKILL.md                    # 主技能文件
├── references/
│   ├── channels.md             # 16 通道搜索实现
│   ├── scoring.md              # 评分框架
│   └── topic-affinity.md       # 话题亲和矩阵
└── scripts/
    └── search-api.py           # 中文平台搜索脚本
```

## 与 Claude Code 版的区别

| 特性 | Claude Code 版 | OpenClaw 版 |
|------|---------------|-------------|
| 通用搜索 | WebSearch 工具 | OpenClaw webSearch |
| 内容提取 | WebFetch | r.jina.ai via curl |
| SKILL.md | 636 行 | ~180 行（精简） |
| Channel 文件 | 16 个独立文件 | 1 个合并文件 |
| 中文平台 | Bash inline | search-api.py 脚本 |

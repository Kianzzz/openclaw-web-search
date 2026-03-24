#!/usr/bin/env python3
"""
中文平台统一搜索 API — OpenClaw web-search skill 专用
支持: zhihu / xiaohongshu / weibo / bilibili / xueqiu / rss
输出: JSON 数组，每条含 title/url/author/content/traffic/date/platform
"""

import argparse
import json
import sys
import time

def load_config(config_path):
    try:
        with open(config_path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def search_zhihu(keyword, config, limit=20):
    import requests
    creds = config.get("credentials", {})
    z_c0 = creds.get("zhihu_z_c0", "")
    d_c0 = creds.get("zhihu_d_c0", "")
    if not z_c0 or not d_c0:
        return {"error": "zhihu credentials missing"}

    url = "https://www.zhihu.com/api/v4/search_v3"
    params = {"q": keyword, "offset": 0, "limit": limit, "sort": "default", "vertical": "general"}
    headers = {
        "Cookie": f"z_c0={z_c0}; d_c0={d_c0}",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
        "Referer": "https://www.zhihu.com/",
        "x-zse-93": "101_3_3.0",
    }
    r = requests.get(url, headers=headers, params=params, timeout=10)
    items = r.json().get("data", [])
    results = []
    for item in items:
        obj = item.get("object", {})
        results.append({
            "title": obj.get("question", {}).get("title", "") or obj.get("title", ""),
            "url": obj.get("url", ""),
            "author": obj.get("author", {}).get("name", ""),
            "content": (obj.get("content", "") or obj.get("excerpt", ""))[:500],
            "traffic": obj.get("voteup_count", 0),
            "date": "",
            "platform": "zhihu"
        })
    return results

def search_weibo(keyword, config, limit=20):
    import requests
    session = requests.Session()
    session.get("https://m.weibo.cn/", headers={
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X)"
    }, timeout=10)

    url = "https://m.weibo.cn/api/container/getIndex"
    params = {"containerid": f"100103type=1&q={keyword}", "page_type": "searchall", "page": 1}
    headers = {"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X)", "Referer": "https://m.weibo.cn/"}
    r = session.get(url, headers=headers, params=params, timeout=10)
    cards = r.json().get("data", {}).get("cards", [])
    results = []
    for card in cards:
        if card.get("card_type") == 9:
            mb = card.get("mblog", {})
            results.append({
                "title": mb.get("text", "")[:80],
                "url": f"https://m.weibo.cn/detail/{mb.get('id', '')}",
                "author": mb.get("user", {}).get("screen_name", ""),
                "content": mb.get("text", "")[:500],
                "traffic": mb.get("reposts_count", 0) + mb.get("attitudes_count", 0),
                "date": mb.get("created_at", ""),
                "platform": "weibo"
            })
    return results[:limit]

def search_bilibili(keyword, config, limit=20):
    import requests
    url = "https://api.bilibili.com/x/web-interface/search/all/v2"
    params = {"keyword": keyword, "page": 1, "pagesize": limit, "search_type": "video"}
    headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)", "Referer": "https://search.bilibili.com/"}
    r = requests.get(url, headers=headers, params=params, timeout=10)
    data = r.json().get("data", {}).get("result", [])
    results = []
    for group in data:
        if group.get("result_type") == "video":
            for v in group.get("data", []):
                results.append({
                    "title": v.get("title", "").replace("<em class=\"keyword\">", "").replace("</em>", ""),
                    "url": v.get("arcurl", ""),
                    "author": v.get("author", ""),
                    "content": v.get("description", "")[:300],
                    "traffic": v.get("play", 0),
                    "date": v.get("pubdate", 0),
                    "platform": "bilibili"
                })
    return results

def search_xueqiu(keyword, config, limit=20):
    import requests
    creds = config.get("credentials", {})
    cookie = creds.get("xueqiu_cookie", "")
    if not cookie:
        return {"error": "xueqiu credentials missing"}

    url = "https://xueqiu.com/query/v1/search/status.json"
    params = {"q": keyword, "count": limit, "sort": "time", "source": "all"}
    headers = {"Cookie": cookie, "User-Agent": "Mozilla/5.0", "Referer": "https://xueqiu.com/"}
    r = requests.get(url, headers=headers, params=params, timeout=10)
    items = r.json().get("list", [])
    results = []
    for item in items:
        results.append({
            "title": (item.get("title", "") or item.get("description", "")[:80]),
            "url": f"https://xueqiu.com{item.get('target', '')}",
            "author": item.get("user", {}).get("screen_name", ""),
            "content": item.get("description", "")[:500],
            "traffic": item.get("reply_count", 0) + item.get("retweet_count", 0),
            "date": item.get("created_at", 0),
            "platform": "xueqiu"
        })
    return results

def search_rss(keyword, config, limit=20):
    try:
        import feedparser
    except ImportError:
        return {"error": "feedparser not installed: pip3 install feedparser"}

    feed_urls = config.get("rss_feeds", [])
    if not feed_urls:
        return {"error": "no rss_feeds configured"}

    kw = keyword.lower()
    results = []
    for url in feed_urls:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:50]:
                title = entry.get("title", "")
                summary = entry.get("summary", entry.get("description", ""))
                if kw in title.lower() or kw in summary.lower():
                    results.append({
                        "title": title,
                        "url": entry.get("link", ""),
                        "author": feed.feed.get("title", ""),
                        "content": summary[:500],
                        "traffic": 0,
                        "date": entry.get("published", ""),
                        "platform": "rss"
                    })
        except Exception:
            continue
    return results[:limit]

PLATFORMS = {
    "zhihu": search_zhihu,
    "weibo": search_weibo,
    "bilibili": search_bilibili,
    "xueqiu": search_xueqiu,
    "rss": search_rss,
}

def main():
    parser = argparse.ArgumentParser(description="中文平台搜索 API")
    parser.add_argument("--platform", required=True, choices=PLATFORMS.keys())
    parser.add_argument("--keyword", required=True)
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--config", default=os.path.expanduser("~/.web-search/config.json"))
    args = parser.parse_args()

    config = load_config(args.config)
    try:
        results = PLATFORMS[args.platform](args.keyword, config, args.limit)
        print(json.dumps(results, ensure_ascii=False, indent=2))
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    import os
    main()

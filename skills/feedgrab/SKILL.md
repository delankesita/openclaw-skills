---
name: feedgrab
description: |
  【多平台内容抓取器】支持 7+ 平台：微信公众号、小红书、X/Twitter、YouTube、B站、Telegram、RSS。
  
  **触发词**：抓取、抓网页、抓文章、抓微信、抓小红书、抓推文、抓视频、抓RSS
  
  支持 X 平台 6 级回退策略，稳定性极高。
version: 1.0.0
author: iBigQiang
tags: [mcp, scraper, wechat, xiaohongshu, twitter, youtube, bilibili, telegram, rss]
---

# feedgrab - 多平台内容抓取器

> GitHub: https://github.com/iBigQiang/feedgrab

## 安装

```bash
pip install feedgrab
```

## 使用方法

```bash
# 微信公众号
feedgrab "https://mp.weixin.qq.com/s/xxx"

# 小红书
feedgrab "https://www.xiaohongshu.com/explore/xxx"

# X/Twitter
feedgrab "https://x.com/user/status/xxx"

# YouTube
feedgrab "https://www.youtube.com/watch?v=xxx"

# B站
feedgrab "https://www.bilibili.com/video/BVxxx"

# Telegram
feedgrab "https://t.me/channel/123"

# RSS
feedgrab "https://example.com/feed.xml"
```

## 平台支持

| 平台 | 特性 |
|------|------|
| 微信公众号 | 图片、视频链接提取 |
| 小红书 | 笔记内容、图片提取 |
| X/Twitter | 6级回退策略 |
| YouTube | 字幕、描述、缩略图 |
| B站 | 字幕、简介提取 |
| Telegram | 公开频道/群组消息 |
| RSS | 标准 RSS/Atom 解析 |

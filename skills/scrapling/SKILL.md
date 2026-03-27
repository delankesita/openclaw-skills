---
name: scrapling
description: |
  【高性能爬虫技能】基于 Scrapling 库，支持隐身爬取、自适应选择器、反检测。
  
  **触发词**：爬虫、抓取、抓网页、爬取、scrape、爬虫隐身、绕过反爬
  
  特点：自适应网站变化、绕过 Cloudflare、比 BeautifulSoup 快 698 倍。
version: 1.0.0
author: OpenClaw
tags: [scraping, crawler, stealth, anti-detection]
---

# Scrapling 高性能爬虫

## 安装

```bash
# 基础安装
pip install scrapling

# 完整安装（含浏览器依赖）
pip install "scrapling[fetchers]"
scrapling install

# 全功能安装（含 AI、CLI）
pip install "scrapling[all]"
scrapling install
```

## 核心特性

| 特性 | 说明 |
|------|------|
| 自适应选择器 | 网站结构变化时自动重新定位元素 |
| 隐身模式 | 使用修改版 Firefox 绕过反爬检测 |
| 高性能 | 比 BeautifulSoup 快 698 倍 |
| 多获取器 | HTTP / Playwright / Firefox 隐身 |
| 异步支持 | 所有获取器均支持异步 |
| 正则集成 | 内置 re() 和 re_first() 方法 |

## 使用示例

### 1. 基础 HTTP 抓取

```python
from scrapling.fetchers import Fetcher

page = Fetcher.get('https://example.com')
print(page.status)  # 200

# CSS 选择器提取
names = page.css('.product-name')
for name in names:
    print(name.text)
```

### 2. 自适应选择器（网站变化自动适应）

```python
from scrapling.fetchers import Fetcher

# 启用自适应
Fetcher.adaptive = True
page = Fetcher.get('https://example.com/products')

# 保存元素特征，网站变化后仍可定位
products = page.css('.product-item', auto_save=True)

# 网站改版后，使用 adaptive 模式
products = page.css('.product-item', adaptive=True)
```

### 3. 隐身模式（绕过反爬）

```python
from scrapling.fetchers import StealthyFetcher

# 单次请求
page = StealthyFetcher.fetch(
    'https://example.com',
    headless=True,
    network_idle=True
)
print(page.status)

# 会话模式（多次请求保持浏览器）
from scrapling.fetchers import StealthySession

with StealthySession(headless=True) as session:
    page1 = session.fetch('https://example.com/page1')
    page2 = session.fetch('https://example.com/page2')
```

### 4. 动态页面（JavaScript 渲染）

```python
from scrapling.fetchers import PlayWrightFetcher

page = PlayWrightFetcher.fetch(
    'https://dynamic-site.com',
    headless=True,
    wait_for='.content-loaded'
)
```

### 5. 代理设置

```python
from scrapling.fetchers import FetcherSession

proxies = {
    "http": "http://user:pass@proxy:8080",
    "https": "http://user:pass@proxy:8080",
}

with FetcherSession() as session:
    page = session.get('https://example.com', proxies=proxies)
```

### 6. 完整电商爬取示例

```python
from scrapling.fetchers import StealthyFetcher

# 使用隐身模式抓取电商
page = StealthyFetcher.fetch(
    'https://shop.example.com/products',
    headless=True
)

products = page.css('.product')
for product in products:
    name = product.css_first('.product-name').text
    price = product.css_first('.price').re_first(r'[\d.,]+')
    image = product.css_first('img').attrib.get('src', '')
    
    print(f"名称: {name}, 价格: ${price}")
```

## 获取器对比

| 获取器 | 用途 | 特点 |
|--------|------|------|
| `Fetcher` | 简单 HTTP 请求 | 最快，无 JS 渲染 |
| `PlayWrightFetcher` | 动态页面 | Chromium 渲染 |
| `StealthyFetcher` | 反爬网站 | 修改版 Firefox，绕过检测 |
| `AsyncFetcher` | 异步 HTTP | 高并发场景 |
| `AsyncStealthyFetcher` | 异步隐身 | 高并发 + 反检测 |

## 注意事项

- `StealthyFetcher` 需要安装浏览器依赖：`scrapling install`
- 自适应功能默认关闭，需设置 `Fetcher.adaptive = True`
- 浏览器模式资源占用较高，建议使用会话复用
- 无内置代理轮换，需配合代理服务使用

## 版本信息

- 版本：1.0.0
- 依赖：scrapling >= 0.2.95
- 更新：2025-03-26

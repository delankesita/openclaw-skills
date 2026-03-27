# scrapling - 高性能爬虫技能

基于 Scrapling 库，支持隐身爬取、自适应选择器、反检测。

## 安装

```bash
# 基础安装
pip install scrapling

# 完整安装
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

## 使用示例

### 基础 HTTP 抓取

```python
from scrapling.fetchers import Fetcher

page = Fetcher.get('https://example.com')
names = page.css('.product-name')
for name in names:
    print(name.text)
```

### 隐身模式

```python
from scrapling.fetchers import StealthyFetcher

page = StealthyFetcher.fetch(
    'https://example.com',
    headless=True
)
```

### 动态页面

```python
from scrapling.fetchers import PlayWrightFetcher

page = PlayWrightFetcher.fetch(
    'https://dynamic-site.com',
    headless=True,
    wait_for='.content-loaded'
)
```

## 获取器对比

| 获取器 | 用途 | 特点 |
|--------|------|------|
| `Fetcher` | 简单 HTTP 请求 | 最快，无 JS 渲染 |
| `PlayWrightFetcher` | 动态页面 | Chromium 渲染 |
| `StealthyFetcher` | 反爬网站 | 修改版 Firefox |

## License

MIT

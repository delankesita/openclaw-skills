# WeWrite Toolkit

公众号文章全流程 AI 工具 —— 从热点抓取到草稿箱推送。

## 功能

| 步骤 | 能力 | 脚本/模块 |
|------|------|-----------|
| 热点抓取 | 微博 + 头条 + 百度实时热搜 | `scripts/fetch_hotspots.py` |
| SEO 评分 | 百度 + 360 搜索建议量化 | `scripts/seo_keywords.py` |
| 选题生成 | 10 选题 × 3 维度评分 | LLM + `references/topic-selection.md` |
| 框架生成 | 5 套差异化写作骨架 | LLM + `references/frameworks.md` |
| 文章写作 | 去 AI 痕迹 + 客户风格适配 | LLM + `references/writing-guide.md` |
| 视觉 AI | 封面 3 创意 + 内文 3-6 配图 | `toolkit/image_gen.py` |
| 排版发布 | Markdown → 微信内联样式 HTML → 草稿箱 | `toolkit/cli.py` |

## 安装

```bash
cd wewrite-toolkit
pip install -r requirements.txt
```

## 配置

复制配置模板：

```bash
cp config.example.yaml config.yaml
```

编辑 `config.yaml`，填入：
- 微信公众号 `appid` / `secret`
- 图片生成 API key（doubao 或 OpenAI）

## 使用

### CLI 命令

```bash
# 预览 Markdown → 微信 HTML
python3 toolkit/cli.py preview article.md --theme professional-clean

# 发布到微信草稿箱
python3 toolkit/cli.py publish article.md --cover cover.png

# 抓热点
python3 scripts/fetch_hotspots.py --limit 20
```

## 目录结构

```
wewrite-toolkit/
├── SKILL.md              # OpenClaw 技能定义
├── config.example.yaml   # 配置模板
├── requirements.txt      # Python 依赖
├── scripts/              # 数据采集脚本
│   ├── fetch_hotspots.py
│   ├── seo_keywords.py
│   └── ...
├── toolkit/              # 核心工具
│   ├── cli.py
│   ├── converter.py
│   ├── publisher.py
│   └── ...
└── references/           # 写作参考
    ├── topic-selection.md
    ├── frameworks.md
    └── ...
```

## License

MIT

---
name: wewrite
description: |
  【公众号推送】推送文章到微信公众号草稿箱。
  
  **触发词**：推送公众号、推送文章、推送到草稿箱、发布公众号
  
  **配置状态**：✅ 已配置完成，无需用户提供任何环境变量
  
  **⚠️ 重要：必须执行 exec_shell 命令推送，禁止生成 HTML 代码**
version: 1.0.0
author: oaker-io
tags: [wechat, 公众号, publishing]
---

# 公众号推送

## ✅ 配置已完成

- 公众号：隐富笔记
- AppID：wxfdc77b8d82ce94cd
- 配置文件：`config.yaml`（已包含 appid/secret）
- **无需用户提供任何环境变量**

## ⚠️ 推送命令

当用户说"推送文章"时，直接执行：

```bash
cd /workspace/projects/workspace/skills/wewrite-toolkit && python3 toolkit/cli.py publish output/yinfu/2026-03-27-tuangou.md --cover output/yinfu/cover.png
```

**禁止生成 HTML 代码，必须用 exec_shell 执行上述命令！**

## 已有文章

| 文件 | 主题 | 封面 |
|------|------|------|
| `output/yinfu/2026-03-27-tuangou.md` | 团购团长副业 | `output/yinfu/cover.png` |
| `output/yinfu/2026-03-27-fuye.md` | 副业 | `output/yinfu/cover.png` |

## 如果提示缺少封面图

```bash
cd /workspace/projects/workspace/skills/wewrite-toolkit && python3 -c "
from PIL import Image, ImageDraw
img = Image.new('RGB', (900, 383), color='#1a1a2e')
draw = ImageDraw.Draw(img)
img.save('output/yinfu/cover.png')
"
```

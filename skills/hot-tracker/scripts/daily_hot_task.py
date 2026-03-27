#!/usr/bin/env python3
"""
每日热点抓取器 + 飞书消息推送
抓取公开平台热点，写入飞书多维表格，发送消息通知
"""
import subprocess
import requests
import json
from datetime import datetime

# 飞书配置
APP_ID = 'cli_a930eb5f2639dcc6'
APP_SECRET = 'HkhNTXAQA0ZG7XA5wojJAhTgXtn5klCA'
APP_TOKEN = 'JOCYbyIo2aYFWqs8uWkcViF7nPb'
TABLE_ID = 'tblxhXQHp86LLiuX'
USER_OPEN_ID = 'ou_ea7683548fb6e9caf4a50aa108f250a0'

def get_feishu_token():
    url = 'https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal'
    resp = requests.post(url, json={'app_id': APP_ID, 'app_secret': APP_SECRET})
    return resp.json().get('tenant_access_token')

def send_feishu_message(title, content):
    """发送飞书消息给用户"""
    token = get_feishu_token()
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    # 构建消息卡片
    card = {
        "config": {"wide_screen_mode": True},
        "header": {
            "title": {"tag": "plain_text", "content": title},
            "template": "blue"
        },
        "elements": [
            {"tag": "markdown", "content": content},
            {"tag": "action", "actions": [
                {
                    "tag": "button",
                    "text": {"tag": "plain_text", "content": "📊 查看热点数据"},
                    "url": f"https://wvp0u12hx0o.feishu.cn/base/{APP_TOKEN}",
                    "type": "primary"
                }
            ]}
        ]
    }
    
    data = {
        "receive_id": USER_OPEN_ID,
        "msg_type": "interactive",
        "content": json.dumps(card)
    }
    
    url = 'https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id'
    resp = requests.post(url, json=data, headers=headers)
    return resp.json().get('code') == 0

def send_feishu_text(text):
    """发送简单文本消息"""
    token = get_feishu_token()
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    data = {
        "receive_id": USER_OPEN_ID,
        "msg_type": "text",
        "content": json.dumps({"text": text})
    }
    
    url = 'https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id'
    resp = requests.post(url, json=data, headers=headers)
    return resp.json().get('code') == 0

def run_browser_command(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
    return result.stdout

def fetch_baidu_hot():
    """抓取百度热搜"""
    print("🔍 抓取百度热搜...")
    items = []
    
    try:
        run_browser_command('agent-browser open "https://top.baidu.com/board?tab=realtime"')
        subprocess.run('sleep 5', shell=True)
        
        output = run_browser_command('agent-browser eval --stdin << \'EOF\'\nconst items = [];\ndocument.querySelectorAll(\'[class*="category-wrap"]\').forEach((row, i) => {\n  const titleEl = row.querySelector(\'a\');\n  if (titleEl && i < 15) {\n    items.push({ title: titleEl.textContent?.trim(), url: titleEl.href || "" });\n  }\n});\nJSON.stringify(items);\nEOF')
        
        json_start = output.find('[')
        if json_start >= 0:
            items = json.loads(output[json_start:output.find(']')+1])
    except Exception as e:
        print(f"   ❌ 百度热搜失败: {e}")
    
    return [('百度', item['title'], item['url']) for item in items if item.get('title')]

def fetch_ithome():
    """抓取IT之家"""
    print("🔍 抓取IT之家...")
    items = []
    
    try:
        run_browser_command('agent-browser open "https://www.ithome.com/"')
        subprocess.run('sleep 5', shell=True)
        
        output = run_browser_command('agent-browser eval --stdin << \'EOF\'\nconst items = [];\ndocument.querySelectorAll(\'a[href*="/0/"]\').forEach(a => {\n  const text = a.textContent?.trim();\n  if (text && text.length > 10 && text.length < 80 && !text.includes("首页")) {\n    items.push({ title: text, url: a.href });\n  }\n});\nconst seen = new Set();\nJSON.stringify(items.filter(i => { if (seen.has(i.title.substring(0,20))) return false; seen.add(i.title.substring(0,20)); return true; }).slice(0, 10));\nEOF')
        
        json_start = output.find('[')
        if json_start >= 0:
            items = json.loads(output[json_start:output.find(']')+1])
    except Exception as e:
        print(f"   ❌ IT之家失败: {e}")
    
    return [('IT之家', item['title'], item['url']) for item in items if item.get('title')]

def write_to_feishu(records):
    """写入飞书多维表格"""
    token = get_feishu_token()
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    success = 0
    for platform, title, url in records:
        fields = {
            '文本': platform,
            '标题': title[:80],
            '作者': platform,
            '粉丝数': 0,
            '点赞': 0,
            '收藏': 0,
            '评论': 0,
            '发布时间': datetime.now().strftime('%Y-%m-%d %H:%M'),
            '分析': '',
            '链接': {'link': url, 'text': '查看详情'}
        }
        
        api_url = f'https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records'
        resp = requests.post(api_url, json={'fields': fields}, headers=headers)
        if resp.json().get('code') == 0:
            success += 1
    
    return success

def main():
    now = datetime.now()
    print(f"\n{'='*50}")
    print(f"🕐 {now.strftime('%Y-%m-%d %H:%M:%S')} 开始抓取")
    print(f"{'='*50}\n")
    
    all_records = []
    
    # 抓取各平台
    all_records.extend(fetch_baidu_hot())
    all_records.extend(fetch_ithome())
    
    print(f"\n📊 共抓取 {len(all_records)} 条")
    
    success = 0
    if all_records:
        print(f"📝 写入飞书...")
        success = write_to_feishu(all_records)
        print(f"✅ 写入 {success} 条")
    
    # 发送飞书消息
    print(f"\n📤 发送飞书消息...")
    
    hot_list = "\n".join([f"• [{p}] {t[:25]}" for p, t, u in all_records[:8]])
    
    msg = f"""🔥 每日热点推送

⏰ {now.strftime('%Y-%m-%d %H:%M')}
📊 抓取 {len(all_records)} 条，写入 {success} 条

{hot_list}

💡 点击按钮查看完整数据"""
    
    if send_feishu_text(msg):
        print("✅ 飞书消息发送成功")
    else:
        print("❌ 飞书消息发送失败")
    
    print(f"\n{'='*50}")
    print("✅ 完成")
    print(f"{'='*50}\n")

if __name__ == '__main__':
    main()

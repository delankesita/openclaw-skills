#!/usr/bin/env python3
"""
真实小红书热点抓取器 - 使用 web-search 获取真实链接
"""
import json
import subprocess
import re
import requests
from datetime import datetime

# 飞书配置
APP_ID = 'cli_a930eb5f2639dcc6'
APP_SECRET = 'HkhNTXAQA0ZG7XA5wojJAhTgXtn5klCA'
APP_TOKEN = 'JOCYbyIo2aYFWqs8uWkcViF7nPb'
TABLE_ID = 'tblxhXQHp86LLiuX'

# 热点关键词
KEYWORDS = ['防晒帽', '防晒衣', '美白', '防晒霜', '遮阳伞']

def get_feishu_token():
    url = 'https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal'
    resp = requests.post(url, json={'app_id': APP_ID, 'app_secret': APP_SECRET})
    return resp.json().get('tenant_access_token')

def search_xiaohongshu(keyword, count=10):
    """搜索小红书相关内容"""
    result = subprocess.run(
        ['coze-coding-ai', 'search', f'"{keyword}" 小红书 笔记 爆款', '--count', str(count), '--format', 'json'],
        capture_output=True, text=True
    )
    
    # 解析 JSON 输出
    output = result.stdout
    # 找到 JSON 部分
    json_start = output.find('{')
    if json_start >= 0:
        json_str = output[json_start:]
        try:
            data = json.loads(json_str)
            return data.get('web_items', [])
        except:
            return []
    return []

def extract_xhs_link(item):
    """从搜索结果中提取小红书链接"""
    url = item.get('url', '')
    title = item.get('title', '')
    snippet = item.get('snippet', '')
    content = item.get('content', '')
    
    # 检查是否是小红书相关
    if 'xiaohongshu' in url.lower() or '小红书' in title or '小红书' in snippet:
        return {
            'title': title,
            'url': url,
            'snippet': snippet[:200] if snippet else '',
            'site': item.get('site_name', '')
        }
    return None

def write_to_feishu(records):
    """写入飞书多维表格"""
    token = get_feishu_token()
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    success = 0
    for record in records:
        fields = {
            '文本': '小红书',
            '标题': record['title'][:100],  # 限制长度
            '作者': record.get('author', '网络搜索'),
            '粉丝数': 0,
            '点赞': 0,
            '收藏': 0,
            '评论': 0,
            '发布时间': record.get('publish_time', ''),
            '分析': '网页搜索结果',
            '链接': {'link': record['url'], 'text': '查看原文'}
        }
        
        url = f'https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records'
        resp = requests.post(url, json={'fields': fields}, headers=headers)
        if resp.json().get('code') == 0:
            success += 1
    
    return success

def main():
    print(f"\n🔍 开始抓取真实小红书热点数据...")
    print(f"{'='*60}")
    
    all_records = []
    
    for keyword in KEYWORDS[:2]:  # 只搜索前2个关键词
        print(f"\n📌 搜索关键词: {keyword}")
        items = search_xiaohongshu(keyword, count=10)
        
        for item in items:
            link_info = extract_xhs_link(item)
            if link_info:
                all_records.append(link_info)
                print(f"   ✅ {link_info['title'][:50]}")
                print(f"      🔗 {link_info['url'][:80]}")
        
        if len(all_records) >= 20:
            break
    
    print(f"\n{'='*60}")
    print(f"📊 搜索到 {len(all_records)} 条相关内容")
    
    if all_records:
        print(f"\n📝 正在写入飞书多维表格...")
        success = write_to_feishu(all_records)
        print(f"✅ 写入成功: {success}/{len(all_records)} 条")
        print(f"🔗 查看数据: https://wvp0u12hx0o.feishu.cn/base/{APP_TOKEN}")
    else:
        print("⚠️ 未找到相关内容")

if __name__ == '__main__':
    main()

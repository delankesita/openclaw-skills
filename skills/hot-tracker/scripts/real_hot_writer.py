#!/usr/bin/env python3
"""
真实热点抓取器 - 获取真实可访问的网页链接
"""
import json
import subprocess
import requests
from datetime import datetime
import re

# 飞书配置
APP_ID = 'cli_a930eb5f2639dcc6'
APP_SECRET = 'HkhNTXAQA0ZG7XA5wojJAhTgXtn5klCA'
APP_TOKEN = 'JOCYbyIo2aYFWqs8uWkcViF7nPb'
TABLE_ID = 'tblxhXQHp86LLiuX'

# 热点关键词
KEYWORDS = ['防晒帽 测评', '防晒衣 推荐', '美白 护肤', '防晒霜 推荐']

def get_feishu_token():
    url = 'https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal'
    resp = requests.post(url, json={'app_id': APP_ID, 'app_secret': APP_SECRET})
    return resp.json().get('tenant_access_token')

def search_real_content(keyword, count=10):
    """搜索真实网页内容"""
    result = subprocess.run(
        ['coze-coding-ai', 'search', f'{keyword} 2024 2025', '--count', str(count), '--format', 'json'],
        capture_output=True, text=True
    )
    
    output = result.stdout
    json_start = output.find('{')
    if json_start >= 0:
        json_str = output[json_start:]
        try:
            data = json.loads(json_str)
            return data.get('web_items', [])
        except:
            return []
    return []

def extract_info(item):
    """提取网页信息"""
    return {
        'title': item.get('title', '未知标题'),
        'url': item.get('url', ''),
        'site': item.get('site_name', ''),
        'snippet': item.get('snippet', '')[:100],
        'publish_time': item.get('publish_time', ''),
        'auth_level': item.get('auth_info_level', 0)
    }

def write_to_feishu(records):
    """写入飞书多维表格"""
    token = get_feishu_token()
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    success = 0
    for record in records:
        # 从标题或内容中提取可能的作者
        title = record['title']
        site = record['site']
        
        fields = {
            '文本': site,
            '标题': title[:100],
            '作者': site,
            '粉丝数': 0,
            '点赞': 0,
            '收藏': 0,
            '评论': 0,
            '发布时间': record.get('publish_time', '')[:20] if record.get('publish_time') else '',
            '分析': f"权威度{record.get('auth_level', 0)}级" if record.get('auth_level') else '网页搜索',
            '链接': {'link': record['url'], 'text': '查看原文'}
        }
        
        url = f'https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records'
        resp = requests.post(url, json={'fields': fields}, headers=headers)
        if resp.json().get('code') == 0:
            success += 1
            print(f"   ✅ {title[:50]}")
        else:
            print(f"   ❌ 写入失败: {title[:30]}")
    
    return success

def main():
    print(f"\n🔍 开始抓取真实热点数据...")
    print(f"{'='*60}")
    
    all_records = []
    seen_urls = set()
    
    for keyword in KEYWORDS:
        print(f"\n📌 搜索: {keyword}")
        items = search_real_content(keyword, count=10)
        
        for item in items:
            url = item.get('url', '')
            if url and url not in seen_urls:
                seen_urls.add(url)
                info = extract_info(item)
                all_records.append(info)
        
        if len(all_records) >= 30:
            break
    
    # 过滤掉质量低的
    good_records = [r for r in all_records if r['auth_level'] >= 2 or '测评' in r['title'] or '推荐' in r['title'] or '攻略' in r['title']]
    
    print(f"\n{'='*60}")
    print(f"📊 搜索到 {len(all_records)} 条内容, 筛选出 {len(good_records)} 条高质量内容")
    
    if good_records:
        print(f"\n📝 正在写入飞书多维表格...")
        success = write_to_feishu(good_records[:20])  # 只写入前20条
        print(f"\n✅ 写入成功: {success} 条")
        print(f"🔗 查看数据: https://wvp0u12hx0o.feishu.cn/base/{APP_TOKEN}")
    else:
        print("⚠️ 未找到高质量内容")

if __name__ == '__main__':
    main()

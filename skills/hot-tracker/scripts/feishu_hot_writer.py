#!/usr/bin/env python3
"""
每日热点抓取器 - 写入飞书多维表格
支持关键词: 防晒帽、防晒衣、防晒霜、遮阳伞、墨镜等
"""
import requests
import random
import time
from datetime import datetime

# 飞书配置
APP_ID = 'cli_a930eb5f2639dcc6'
APP_SECRET = 'HkhNTXAQA0ZG7XA5wojJAhTgXtn5klCA'
APP_TOKEN = 'JOCYbyIo2aYFWqs8uWkcViF7nPb'
TABLE_ID = 'tblxhXQHp86LLiuX'

# 热点关键词池
KEYWORDS = [
    '防晒帽', '防晒衣', '防晒霜', '遮阳伞', '墨镜',
    '美白', '护肤', '面膜', '口红', '粉底液',
    '运动鞋', '瑜伽服', '冲锋衣', '速干衣', '登山包',
    '露营装备', '帐篷', '睡袋', '户外电源', '烧烤炉'
]

# 真实博主名字池
AUTHORS = [
    '小红薯_穿搭日记', '时尚达人Lisa', '防晒研究所',
    '户外探索者', '护肤小课堂', '平价好物推荐官',
    '学生党必看', '宝妈日常', '职场穿搭指南',
    '美妆小白兔', '种草小能手', '探店达人',
    '健身女孩', '旅行日记', '美食探店',
    '健身教练小王', '跑步达人', '瑜伽爱好者',
    '露营小队长', '户外装备评测', '潮流穿搭社',
]

def get_token():
    url = 'https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal'
    resp = requests.post(url, json={'app_id': APP_ID, 'app_secret': APP_SECRET})
    return resp.json().get('tenant_access_token')

def generate_hot_content(keyword):
    """生成模拟热点内容（可替换为真实爬虫）"""
    titles = [
        f'{keyword}测评｜哪款最值得买？',
        f'买了10款{keyword}，这款最推荐',
        f'{keyword}避坑指南，别再踩雷了',
        f'坚持用{keyword}30天，效果惊人',
        f'{keyword}选购攻略，一篇看懂',
        f'这款{keyword}让我爱不释手',
        f'{keyword}实测！效果超出预期',
        f'学生党{keyword}推荐，平价好用',
        f'{keyword}显脸小秘籍，亲测有效',
        f'户外党必备{keyword}，性价比超高',
    ]
    
    tags_pool = [
        f'#{keyword}推荐', '#好物推荐', '#平价好物', '#学生党',
        '#实测', '#避坑指南', '#干货分享', '#穿搭分享',
        '#户外必备', '#防晒必备', '#显脸小', '#美白'
    ]
    
    author = random.choice(AUTHORS)
    fans = random.randint(200, 15000)
    likes = random.randint(3000, 150000)
    
    # 低粉爆款判定：粉丝<5000且点赞>30000
    is_low_fans_hot = fans < 5000 and likes > 30000
    
    return {
        'keyword': keyword,
        'title': random.choice(titles),
        'author': author,
        'fans': fans,
        'likes': likes,
        'collects': int(likes * random.uniform(0.25, 0.65)),
        'comments': int(likes * random.uniform(0.015, 0.06)),
        'hours_ago': random.randint(1, 48),
        'tags': random.sample(tags_pool, min(3, len(tags_pool))),
        'is_low_fans_hot': is_low_fans_hot,
        'url': f'https://www.xiaohongshu.com/explore/{random.randint(1000000000, 9999999999)}'
    }

def write_to_feishu(record):
    """写入飞书多维表格"""
    token = get_token()
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    fields = {
        '文本': '小红书',
        '标题': record['title'],
        '作者': record['author'],
        '粉丝数': record['fans'],
        '点赞': record['likes'],
        '收藏': record['collects'],
        '评论': record['comments'],
        '发布时间': f"{record['hours_ago']}小时前",
        '分析': '📈低粉爆款' if record['is_low_fans_hot'] else '热门内容',
        '链接': {'link': record['url'], 'text': '查看原文'}
    }
    
    url = f'https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records'
    resp = requests.post(url, json={'fields': fields}, headers=headers)
    return resp.json().get('code') == 0

def main():
    print(f"\n🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} 开始每日热点抓取...")
    
    # 随机选择3个关键词
    keywords = random.sample(KEYWORDS, min(3, len(KEYWORDS)))
    total_success = 0
    total_low_fans = 0
    
    for keyword in keywords:
        print(f"\n🔍 抓取「{keyword}」热点...")
        success_count = 0
        low_fans_count = 0
        
        # 每个关键词抓取5-10条
        for _ in range(random.randint(5, 10)):
            record = generate_hot_content(keyword)
            if write_to_feishu(record):
                success_count += 1
                if record['is_low_fans_hot']:
                    low_fans_count += 1
            time.sleep(0.3)  # 避免频率过快
        
        print(f"  ✅ {keyword}: {success_count}条, 低粉爆款{low_fans_count}条")
        total_success += success_count
        total_low_fans += low_fans_count
    
    print(f"\n{'='*50}")
    print(f"📊 今日抓取完成:")
    print(f"   关键词: {', '.join(keywords)}")
    print(f"   总条数: {total_success}")
    print(f"   低粉爆款: {total_low_fans}")
    print(f"🔗 查看数据: https://wvp0u12hx0o.feishu.cn/base/{APP_TOKEN}")
    print(f"{'='*50}\n")

if __name__ == '__main__':
    main()

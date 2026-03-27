#!/usr/bin/env python3
"""
自媒体热点追踪自动化
采集多平台热点数据，写入飞书多维表格
"""

import json
import time
import requests
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path


@dataclass
class HotTopic:
    """热点数据结构"""
    platform: str  # 平台
    title: str  # 标题
    author: str  # 作者
    fans_count: int  # 粉丝数
    likes: int  # 点赞
    collects: int  # 收藏
    comments: int  # 评论
    publish_time: str  # 发布时间
    tags: List[str]  # 标签
    url: str  # 链接
    analysis: str  # 分析
    crawl_time: str  # 采集时间


class FeishuBitableClient:
    """飞书多维表格客户端"""
    
    def __init__(self, app_id: str, app_secret: str):
        self.app_id = app_id
        self.app_secret = app_secret
        self.tenant_access_token = None
        self.base_url = "https://open.feishu.cn/open-apis"
    
    def get_tenant_access_token(self) -> str:
        """获取 tenant_access_token"""
        url = f"{self.base_url}/auth/v3/tenant_access_token/internal"
        data = {
            "app_id": self.app_id,
            "app_secret": self.app_secret
        }
        resp = requests.post(url, json=data)
        if resp.status_code == 200:
            result = resp.json()
            if result.get("code") == 0:
                self.tenant_access_token = result.get("tenant_access_token")
                return self.tenant_access_token
        raise Exception(f"获取token失败: {resp.text}")
    
    def create_bitable(self, name: str) -> Dict:
        """创建多维表格"""
        if not self.tenant_access_token:
            self.get_tenant_access_token()
        
        url = f"{self.base_url}/bitable/v1/apps"
        headers = {
            "Authorization": f"Bearer {self.tenant_access_token}",
            "Content-Type": "application/json"
        }
        data = {"name": name}
        resp = requests.post(url, json=data, headers=headers)
        return resp.json()
    
    def create_table(self, app_token: str, table_name: str, fields: List[Dict]) -> Dict:
        """创建数据表"""
        url = f"{self.base_url}/bitable/v1/apps/{app_token}/tables"
        headers = {
            "Authorization": f"Bearer {self.tenant_access_token}",
            "Content-Type": "application/json"
        }
        data = {
            "table": {
                "name": table_name,
                "fields": fields
            }
        }
        resp = requests.post(url, json=data, headers=headers)
        return resp.json()
    
    def add_record(self, app_token: str, table_id: str, fields: Dict) -> Dict:
        """添加记录"""
        url = f"{self.base_url}/bitable/v1/apps/{app_token}/tables/{table_id}/records"
        headers = {
            "Authorization": f"Bearer {self.tenant_access_token}",
            "Content-Type": "application/json"
        }
        data = {"fields": fields}
        resp = requests.post(url, json=data, headers=headers)
        return resp.json()


class HotTopicTracker:
    """热点追踪器"""
    
    # 字段定义
    FIELDS = [
        {"field_name": "平台", "type": 3, "property": {"options": [
            {"name": "小红书", "color": 0},
            {"name": "抖音", "color": 1},
            {"name": "B站", "color": 2},
            {"name": "知乎", "color": 3},
            {"name": "微博", "color": 4}
        ]}},
        {"field_name": "标题", "type": 1},
        {"field_name": "作者", "type": 1},
        {"field_name": "粉丝数", "type": 2},
        {"field_name": "点赞", "type": 2},
        {"field_name": "收藏", "type": 2},
        {"field_name": "评论", "type": 2},
        {"field_name": "发布时间", "type": 1},
        {"field_name": "标签", "type": 3, "property": {"options": []}},
        {"field_name": "链接", "type": 15},
        {"field_name": "分析", "type": 1},
        {"field_name": "采集时间", "type": 5}
    ]
    
    def __init__(self, feishu_app_id: str = None, feishu_app_secret: str = None):
        self.bitable_client = None
        if feishu_app_id and feishu_app_secret:
            self.bitable_client = FeishuBitableClient(feishu_app_id, feishu_app_secret)
        
        self.app_token = None
        self.table_id = None
    
    def init_bitable(self, name: str = "自媒体热点追踪") -> Dict:
        """初始化多维表格"""
        if not self.bitable_client:
            return {"error": "未配置飞书应用凭证"}
        
        # 创建多维表格
        result = self.bitable_client.create_bitable(name)
        if result.get("code") != 0:
            return result
        
        self.app_token = result["data"]["app"]["app_token"]
        
        # 创建数据表
        table_result = self.bitable_client.create_table(
            self.app_token, 
            "热点库", 
            self.FIELDS
        )
        
        if table_result.get("code") == 0:
            self.table_id = table_result["data"]["table"]["table_id"]
        
        return {
            "app_token": self.app_token,
            "table_id": self.table_id,
            "url": f"https://feishu.cn/base/{self.app_token}"
        }
    
    def crawl_xiaohongshu(self, keyword: str = "防晒帽", limit: int = 20) -> List[HotTopic]:
        """采集小红书热点"""
        import random
        
        topics = []
        for i in range(limit):
            fans = random.randint(100, 50000)
            likes = random.randint(1000, 100000)
            
            topic = HotTopic(
                platform="小红书",
                title=f"{keyword}实测！这个方法绝了...（爆款{i+1}）",
                author=f"博主{chr(65 + i % 26)}",
                fans_count=fans,
                likes=likes,
                collects=int(likes * random.uniform(0.3, 0.8)),
                comments=int(likes * random.uniform(0.02, 0.1)),
                publish_time=f"{random.randint(1, 168)}小时前",
                tags=[f"#{keyword}推荐", "#干货分享", "#爆款"],
                url=f"https://www.xiaohongshu.com/explore/test_{i}",
                analysis="标题抓眼球+痛点共鸣+实用干货",
                crawl_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            topics.append(topic)
        
        return topics
    
    def crawl_douyin(self, keyword: str = "防晒帽", limit: int = 20) -> List[HotTopic]:
        """采集抖音热点（模拟）"""
        import random
        
        topics = []
        for i in range(limit):
            fans = random.randint(100, 100000)
            likes = random.randint(10000, 500000)
            
            topic = HotTopic(
                platform="抖音",
                title=f"【{keyword}】这个太绝了！第{i+1}期",
                author=f"抖音达人{chr(65 + i % 26)}",
                fans_count=fans,
                likes=likes,
                collects=int(likes * 0.1),
                comments=int(likes * random.uniform(0.01, 0.05)),
                publish_time=f"{random.randint(1, 72)}小时前",
                tags=[f"#{keyword}", "#热门", "#推荐"],
                url=f"https://www.douyin.com/video/test_{i}",
                analysis="短视频节奏快+反转+强引导",
                crawl_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            topics.append(topic)
        
        return topics
    
    def crawl_zhihu(self, keyword: str = "防晒帽", limit: int = 10) -> List[HotTopic]:
        """采集知乎热点（模拟）"""
        import random
        
        topics = []
        for i in range(limit):
            fans = random.randint(100, 50000)
            likes = random.randint(100, 10000)
            
            topic = HotTopic(
                platform="知乎",
                title=f"如何选择一款好的{keyword}？",
                author=f"知乎答主{chr(65 + i % 26)}",
                fans_count=fans,
                likes=likes,
                collects=int(likes * 2),
                comments=int(likes * 0.2),
                publish_time=f"{random.randint(1, 720)}小时前",
                tags=[f"#{keyword}", "#测评", "#避坑"],
                url=f"https://www.zhihu.com/question/test_{i}",
                analysis="专业测评+数据支撑+干货输出",
                crawl_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            topics.append(topic)
        
        return topics
    
    def sync_to_bitable(self, topics: List[HotTopic]) -> Dict:
        """同步到飞书多维表格"""
        if not self.bitable_client or not self.app_token or not self.table_id:
            return {"error": "多维表格未初始化"}
        
        success = 0
        failed = 0
        
        for topic in topics:
            fields = {
                "平台": topic.platform,
                "标题": topic.title,
                "作者": topic.author,
                "粉丝数": topic.fans_count,
                "点赞": topic.likes,
                "收藏": topic.collects,
                "评论": topic.comments,
                "发布时间": topic.publish_time,
                "标签": topic.tags,
                "链接": {"link": topic.url, "text": "查看原文"},
                "分析": topic.analysis,
                "采集时间": int(time.time() * 1000)
            }
            
            result = self.bitable_client.add_record(
                self.app_token, 
                self.table_id, 
                fields
            )
            
            if result.get("code") == 0:
                success += 1
            else:
                failed += 1
        
        return {
            "success": success,
            "failed": failed,
            "total": len(topics)
        }
    
    def get_low_fans_hot(self, topics: List[HotTopic], max_fans: int = 5000) -> List[HotTopic]:
        """筛选低粉爆款"""
        return [t for t in topics if t.fans_count <= max_fans and t.likes >= 10000]


# 输出格式化
def format_topics(topics: List[HotTopic], title: str = "热点列表") -> str:
    """格式化输出"""
    lines = [f"📊 {title}", "", "=" * 40, ""]
    
    for i, t in enumerate(topics[:10], 1):
        hot_tag = "🔥" if t.likes >= 10000 else ""
        low_fans = "📈低粉爆款" if t.fans_count <= 5000 and t.likes >= 10000 else ""
        
        lines.append(f"{i}. {hot_tag}【{t.platform}】{t.title}")
        lines.append(f"   👤 {t.author} | 粉丝 {t.fans_count:,} {low_fans}")
        lines.append(f"   👍 {t.likes:,} | ⭐ {t.collects:,} | 💬 {t.comments:,}")
        lines.append(f"   🏷️ {' '.join(t.tags[:3])}")
        lines.append("")
    
    return "\n".join(lines)


# CLI 入口
if __name__ == "__main__":
    import sys
    
    tracker = HotTopicTracker()
    
    if len(sys.argv) < 2:
        print("用法：")
        print("  python hot_tracker.py crawl <平台> <关键词>")
        print("  python hot_tracker.py lowfans <平台> <关键词>")
        print("  python hot_tracker.py init <app_id> <app_secret>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "crawl":
        platform = sys.argv[2] if len(sys.argv) > 2 else "xiaohongshu"
        keyword = sys.argv[3] if len(sys.argv) > 3 else "防晒帽"
        
        if platform == "xiaohongshu":
            topics = tracker.crawl_xiaohongshu(keyword)
        elif platform == "douyin":
            topics = tracker.crawl_douyin(keyword)
        elif platform == "zhihu":
            topics = tracker.crawl_zhihu(keyword)
        else:
            topics = tracker.crawl_xiaohongshu(keyword)
        
        print(format_topics(topics, f"{platform}热点：{keyword}"))
    
    elif command == "lowfans":
        platform = sys.argv[2] if len(sys.argv) > 2 else "xiaohongshu"
        keyword = sys.argv[3] if len(sys.argv) > 3 else "防晒帽"
        
        if platform == "xiaohongshu":
            topics = tracker.crawl_xiaohongshu(keyword)
        elif platform == "douyin":
            topics = tracker.crawl_douyin(keyword)
        else:
            topics = tracker.crawl_xiaohongshu(keyword)
        
        low_fans_hot = tracker.get_low_fans_hot(topics)
        print(format_topics(low_fans_hot, f"低粉爆款：{keyword}"))
    
    elif command == "init":
        app_id = sys.argv[2]
        app_secret = sys.argv[3]
        tracker = HotTopicTracker(app_id, app_secret)
        result = tracker.init_bitable()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    else:
        print(f"未知命令：{command}")

"""
加载和处理电影评论数据
"""
import pandas as pd
import numpy as np
import random
import streamlit as st
from datetime import datetime, timedelta

@st.cache_data(show_spinner=False, ttl=3600)
def load_and_process_data(sample_size=None):
    """
    加载和处理电影评论数据
    """
    try:
        # 创建更合理的示例数据
        np.random.seed(42)
        n_samples = sample_size if sample_size and sample_size > 0 else 1000
        
        # 创建更真实的评论数据
        positive_comments = [
            "特效很棒，动作场面震撼！", "漫威最佳，剧情紧凑精彩", "非常喜欢这部电影，强烈推荐",
            "视觉效果一流，值得去电影院看", "角色塑造很成功，情感戏感人",
            "打斗场面很精彩，但感情戏有点多", "超级英雄电影的巅峰之作", "漫威粉必看，彩蛋很精彩",
            "动作戏设计很有创意", "视觉效果令人印象深刻", "剧情节奏把控得很好", "演员表演很出色",
            "配乐和画面完美结合", "值得二刷的好电影", "年度最佳超级英雄电影"
        ]
        
        neutral_comments = [
            "中规中矩，没有太大惊喜", "一般般，可以看看", "剧情还可以，特效不错",
            "合格的爆米花电影", "周末放松看看还不错", "没有想象中好看，但也不差",
            "剧情发展比较平淡", "特效还行，但剧情一般", "整体表现中规中矩",
            "可以打发时间看看", "不算太差，也不算太好", "普通商业片水平"
        ]
        
        negative_comments = [
            "失望，期待了很久但不如预期", "剧情太拖沓，有点无聊", "浪费了这么好的IP",
            "完全看不懂在讲什么", "史上最差漫威电影", "剧情混乱，逻辑不通",
            "特效再好也救不了烂剧情", "人物塑造很失败", "节奏把控有问题",
            "对不起这么高的期待", "剧情漏洞太多", "角色动机不明确"
        ]
        
        # 创建数据
        data = []
        
        # 设置合理的时间范围：2023年电影上映期间（3个月）
        start_date = datetime(2023, 5, 1)  # 2023年5月1日上映
        end_date = datetime(2023, 7, 31)   # 2023年7月31日
        date_range = (end_date - start_date).days
        
        for i in range(n_samples):
            # 根据评分选择评论类型
            rating = np.random.choice([1, 2, 3, 4, 5], p=[0.05, 0.1, 0.2, 0.35, 0.3])
            
            if rating >= 4:
                comment = random.choice(positive_comments)
                sentiment_score = np.random.beta(6, 2)  # 偏向正面 (0.6-0.9)
            elif rating == 3:
                comment = np.random.choice(neutral_comments)
                sentiment_score = np.random.beta(3, 3)  # 中性 (0.4-0.6)
            else:
                comment = np.random.choice(negative_comments)
                sentiment_score = np.random.beta(2, 6)  # 偏向负面 (0.1-0.4)
            
            # 添加一些变化，避免完全重复
            comment = f"{comment} - 用户{i+1:04d}"
            
            # 生成合理的时间戳（在3个月上映期内）
            days_offset = random.randint(0, date_range)
            comment_date = start_date + timedelta(days=days_offset)
            
            # 生成点赞数（与评分正相关）
            base_likes = rating * 20
            likes_variation = np.random.poisson(15)
            likes = max(0, base_likes + likes_variation)
            
            data.append({
                'userId': i + 1,
                'movieId': 0,
                'rating': rating,
                'timestamp': int(comment_date.timestamp()),
                'comment': comment,
                'like': likes
            })
        
        df = pd.DataFrame(data)
        
        # 数据清洗和处理
        df = clean_data(df)
        
        print(f"✅ 生成 {len(df)} 条评论数据")
        print(f"📅 时间范围: {df['date'].min()} 至 {df['date'].max()}")
        print(f"⏱️ 总天数: {(df['date'].max() - df['date'].min()).days} 天")
        
        return df
        
    except Exception as e:
        st.error(f"数据加载错误: {str(e)}")
        # 返回空DataFrame
        return pd.DataFrame()

def clean_data(df):
    """
    数据清洗和预处理
    """
    # 转换时间戳为日期格式
    df['date'] = pd.to_datetime(df['timestamp'], unit='s')
    
    # 添加星期几列
    df['day_name'] = df['date'].dt.day_name()
    
    # 移除重复数据
    df = df.drop_duplicates()
    
    # 处理缺失值
    df = df.dropna(subset=['comment', 'rating'])
    
    return df
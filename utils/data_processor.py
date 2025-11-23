"""
执行情感分析
"""
import streamlit as st
import numpy as np
from snownlp import SnowNLP

def perform_sentiment_analysis(df, threshold=0.6):
    """
    执行情感分析
    """
    try:
        def get_sentiment(comment):
            try:
                s = SnowNLP(str(comment))
                return s.sentiments
            except:
                return 0.5
        
        def categorize_sentiment(score, threshold):
            if score >= threshold:
                return 'positive'
            elif score <= (1 - threshold):
                return 'negative'
            else:
                return 'neutral'
        
        # 情感分析
        st.info("正在进行情感分析...")
        df['sentiment_score'] = df['comment'].apply(get_sentiment)
        df['sentiment'] = df['sentiment_score'].apply(
            lambda x: categorize_sentiment(x, threshold)
        )
        
        st.success("情感分析完成！")
        return df
        
    except Exception as e:
        st.error(f"情感分析失败: {str(e)}")
        # 返回模拟的情感分析结果
        return add_mock_sentiment(df)

def add_mock_sentiment(df):
    """
    添加模拟的情感分析结果（当真实分析失败时使用）
    """
    np.random.seed(42)
    
    # 根据评分生成相关的情感分数
    df['sentiment_score'] = df['rating'].apply(
        lambda x: np.clip(np.random.normal(x/5, 0.15), 0, 1)
    )
    
    # 分类情感
    df['sentiment'] = df['sentiment_score'].apply(
        lambda x: 'positive' if x >= 0.6 else 'negative' if x <= 0.4 else 'neutral'
    )
    
    st.warning("使用模拟的情感分析结果替代")
    return df
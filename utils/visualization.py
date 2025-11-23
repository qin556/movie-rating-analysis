import plotly.express as px
import plotly.graph_objects as go
import plotly.figure_factory as ff
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

def create_rating_distribution(df):
    """创建评分分布图"""
    rating_counts = df['rating'].value_counts().sort_index()
    
    fig = px.bar(
        x=rating_counts.index,
        y=rating_counts.values,
        title="评分分布",
        labels={'x': '评分', 'y': '评论数量'},
        color=rating_counts.values,
        color_continuous_scale='Blues'
    )
    
    fig.update_layout(
        xaxis=dict(tickmode='linear', dtick=1),
        showlegend=False
    )
    
    return fig

def create_sentiment_distribution(df):
    """创建情感分布图"""
    sentiment_counts = df['sentiment'].value_counts()
    
    fig = px.pie(
        values=sentiment_counts.values,
        names=sentiment_counts.index,
        title="情感分布",
        color=sentiment_counts.index,
        color_discrete_map={
            'positive': '#2ecc71',
            'neutral': '#f39c12', 
            'negative': '#e74c3c'
        }
    )
    
    return fig

def create_rating_sentiment_heatmap(df):
    """创建评分-情感热力图"""
    pivot_table = pd.crosstab(df['rating'], df['sentiment'], normalize='index') * 100
    
    fig = px.imshow(
        pivot_table,
        title="评分 vs 情感分布热力图",
        labels=dict(x="情感", y="评分", color="百分比"),
        aspect="auto",
        color_continuous_scale="Blues"
    )
    
    return fig

def create_temporal_trend(df, period='M'):
    """创建时间趋势图"""
    df_temp = df.copy()
    df_temp.set_index('date', inplace=True)
    
    # 按时间周期聚合
    trends = df_temp.resample(period).agg({
        'rating': 'mean',
        'sentiment_score': 'mean',
        'like': 'mean',
        'userId': 'count'
    }).rename(columns={'userId': 'review_count'})
    
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('平均评分趋势', '平均情感分趋势', '平均点赞数趋势', '评论数量趋势'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    # 平均评分
    fig.add_trace(
        go.Scatter(x=trends.index, y=trends['rating'], name="平均评分"),
        row=1, col=1
    )
    
    # 平均情感分
    fig.add_trace(
        go.Scatter(x=trends.index, y=trends['sentiment_score'], name="平均情感分"),
        row=1, col=2
    )
    
    # 平均点赞数
    fig.add_trace(
        go.Scatter(x=trends.index, y=trends['like'], name="平均点赞数"),
        row=2, col=1
    )
    
    # 评论数量
    fig.add_trace(
        go.Bar(x=trends.index, y=trends['review_count'], name="评论数量"),
        row=2, col=2
    )
    
    fig.update_layout(height=600, showlegend=False, title_text="时间趋势分析")
    
    return fig

def create_correlation_analysis(df):
    """创建相关性分析图"""
    fig = px.scatter(
        df, 
        x='rating', 
        y='sentiment_score',
        color='sentiment',
        size='like',
        title="评分 vs 情感分相关性分析",
        labels={'rating': '评分', 'sentiment_score': '情感分数'},
        color_discrete_map={
            'positive': '#2ecc71',
            'neutral': '#f39c12',
            'negative': '#e74c3c'
        }
    )
    
    # 添加趋势线
    fig.add_trace(
        go.Scatter(
            x=df['rating'],
            y=np.poly1d(np.polyfit(df['rating'], df['sentiment_score'], 1))(df['rating']),
            mode='lines',
            name='趋势线',
            line=dict(color='red', dash='dash')
        )
    )
    
    return fig
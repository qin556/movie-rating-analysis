import streamlit as st  # 这行必须存在且未被注释
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from datetime import datetime
def calculate_metrics(df):
    """计算数据概览所需的指标"""
    if df.empty:
        return {
            'total_reviews': 0,
            'avg_rating': 0,
            'avg_sentiment': 0,
            'rating_sentiment_correlation': 0,
            'min_date': pd.NaT,
            'max_date': pd.NaT,
            'total_days': 0
        }
    
    # 基本指标
    total_reviews = len(df)
    avg_rating = df['rating'].mean()
    avg_sentiment = df['sentiment_score'].mean() if 'sentiment_score' in df.columns else 0
    rating_sentiment_correlation = df['rating'].corr(df['sentiment_score']) if 'sentiment_score' in df.columns else 0
    
    # 日期指标
    min_date = df['date'].min() if 'date' in df.columns else pd.NaT
    max_date = df['date'].max() if 'date' in df.columns else pd.NaT
    total_days = (max_date - min_date).days if not pd.isna(min_date) and not pd.isna(max_date) else 0
    
    return {
        'total_reviews': total_reviews,
        'avg_rating': avg_rating,
        'avg_sentiment': avg_sentiment,
        'rating_sentiment_correlation': rating_sentiment_correlation,
        'min_date': min_date,
        'max_date': max_date,
        'total_days': total_days
    }

def create_rating_distribution(df):
    """创建评分分布图表"""
    rating_counts = df['rating'].value_counts().sort_index()
    
    fig = px.bar(
        x=rating_counts.index,
        y=rating_counts.values,
        title="Rating Distribution",
        labels={'x': 'Rating', 'y': 'Number of Reviews'},
        color=rating_counts.values,
        color_continuous_scale='Viridis'
    )
    fig.update_layout(xaxis=dict(tickmode='linear', dtick=1))
    return fig

def create_sentiment_distribution(df):
    """创建情感分布图表"""
    if 'sentiment' not in df.columns:
        return None
    
    sentiment_counts = df['sentiment'].value_counts()
    
    fig = px.bar(
        x=sentiment_counts.index,
        y=sentiment_counts.values,
        title="Sentiment Distribution",
        labels={'x': 'Sentiment', 'y': 'Number of Reviews'},
        color=sentiment_counts.index,
        color_discrete_map={
            'positive': '#2ecc71',
            'neutral': '#f39c12',
            'negative': '#e74c3c'
        }
    )
    return fig

def render(df):
    st.header("📊 Data Overview")
    
    # 计算指标
    metrics = calculate_metrics(df)
    
    st.subheader("Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Reviews", f"{metrics['total_reviews']:,}")
    
    with col2:
        st.metric("Average Rating", f"{metrics['avg_rating']:.2f}")
    
    with col3:
        st.metric("Average Sentiment Score", f"{metrics['avg_sentiment']:.3f}")
    
    with col4:
        st.metric("Rating-Sentiment Correlation", f"{metrics['rating_sentiment_correlation']:.3f}")
    
    # 时间范围信息
    st.subheader("📅 Time Range Information")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if not pd.isna(metrics['min_date']):
            st.metric("Start Date", metrics['min_date'].strftime('%Y-%m-%d'))
        else:
            st.metric("Start Date", "N/A")
    
    with col2:
        if not pd.isna(metrics['max_date']):
            st.metric("End Date", metrics['max_date'].strftime('%Y-%m-%d'))
        else:
            st.metric("End Date", "N/A")
    
    with col3:
        st.metric("Time Span", f"{metrics['total_days']} days")
    
    # 数据分布分析
    st.subheader("Data Distribution Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_rating = create_rating_distribution(df)
        st.plotly_chart(fig_rating, width='stretch', key="rating_dist_chart")
    
    with col2:
        fig_sentiment = create_sentiment_distribution(df)
        if fig_sentiment:
            st.plotly_chart(fig_sentiment, width='stretch', key="sentiment_dist_chart")
        else:
            st.info("No sentiment data available")
    
    # 时间分布分析
    st.subheader("Time Distribution Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 每日评论数量趋势
        if 'date' in df.columns:
            daily_counts = df.groupby(df['date'].dt.date).size()
            fig_daily = px.line(
                x=daily_counts.index,
                y=daily_counts.values,
                title="Daily Review Count Trend",
                labels={'x': 'Date', 'y': 'Number of Reviews'}
            )
            fig_daily.update_layout(
                xaxis_title="Date",
                yaxis_title="Number of Reviews"
            )
            st.plotly_chart(fig_daily, width='stretch', key="daily_trend_chart")
        else:
            st.info("No date data available")
    
    with col2:
        # 每周分布
        if 'date' in df.columns:
            # 添加星期列
            df['day_name'] = df['date'].dt.day_name()
            
            weekday_counts = df['day_name'].value_counts().reindex([
                'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
            ])
            
            fig_weekly = px.bar(
                x=weekday_counts.index,
                y=weekday_counts.values,
                title="Weekly Review Distribution",
                labels={'x': 'Day of Week', 'y': 'Number of Reviews'},
                color=weekday_counts.values,
                color_continuous_scale='viridis'
            )
            st.plotly_chart(fig_weekly, width='stretch', key="weekly_dist_chart")
        else:
            st.info("No date data available")
    
    # 数据样本展示
    st.subheader("Data Sample")
    
    with st.expander("View first 10 review records"):
        if not df.empty:
            display_columns = ['rating', 'comment', 'sentiment', 'sentiment_score', 'like', 'date']
            display_columns = [col for col in display_columns if col in df.columns]
            
            display_df = df[display_columns].head(10)
            # 格式化日期显示
            if 'date' in display_df.columns:
                display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')
            st.dataframe(display_df, width='stretch', key="data_sample_table")
        else:
            st.info("No data available")
    
    # 数据质量检查
    st.subheader("Data Quality Check")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        missing_comments = df['comment'].isna().sum() if 'comment' in df.columns else 0
        st.metric("Missing Comments", missing_comments)
    
    with col2:
        duplicate_comments = df.duplicated(subset=['comment']).sum() if 'comment' in df.columns else 0
        st.metric("Duplicate Comments", duplicate_comments)
    
    with col3:
        short_comments = df[df['comment'].str.len() < 5].shape[0] if 'comment' in df.columns else 0
        st.metric("Short Comments (<5 chars)", short_comments)
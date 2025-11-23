import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from collections import Counter  # 添加这行导入语句
import jieba  # 确保之前已经添加了 jieba 的导入

def get_top_words(df, sentiment_option, top_n=15):
    """获取高频词（模拟数据）"""
    try:
        # 根据情感类型返回模拟高频词数据
        if sentiment_option == '积极评论':
            return [
                ('特效', 45), ('动作', 38), ('漫威', 35), ('精彩', 32), ('震撼', 28),
                ('好看', 25), ('喜欢', 22), ('优秀', 20), ('完美', 18), ('推荐', 15),
                ('棒', 12), ('精彩绝伦', 10), ('超级', 9), ('喜欢看', 8), ('好看极了', 7)
            ]
        elif sentiment_option == '消极评论':
            return [
                ('剧情', 40), ('拖沓', 32), ('失望', 28), ('一般', 25), ('不如', 22),
                ('混乱', 18), ('无聊', 15), ('问题', 12), ('糟糕', 10), ('浪费时间', 8),
                ('差劲', 7), ('难看', 6), ('失望透顶', 5), ('不推荐', 4), ('垃圾', 3)
            ]
        elif sentiment_option == '中性评论':
            return [
                ('剧情', 30), ('特效', 25), ('一般', 22), ('还行', 18), ('可以', 15),
                ('场面', 12), ('故事', 10), ('角色', 9), ('表演', 8), ('画面', 7),
                ('音乐', 6), ('节奏', 5), ('情节', 4), ('制作', 3), ('风格', 2)
            ]
        else:  # 全部评论
            return [
                ('剧情', 50), ('特效', 45), ('动作', 40), ('精彩', 35), ('好看', 30),
                ('一般', 28), ('失望', 25), ('漫威', 22), ('场面', 20), ('角色', 18),
                ('节奏', 15), ('表演', 12), ('喜欢', 10), ('拖沓', 9), ('推荐', 8)
            ]
    except Exception as e:
        st.warning(f"获取高频词时出错: {e}")
        return None
def display_sentiment_keywords(df, sentiment_option):
    """显示情感关键词统计"""
    # 筛选数据
    if sentiment_option == '全部评论':
        filtered_df = df
    else:
        sentiment_map = {'积极评论': 'positive', '中性评论': 'neutral', '消极评论': 'negative'}
        filtered_df = df[df['sentiment'] == sentiment_map.get(sentiment_option, 'positive')]
    
    if filtered_df.empty:
        st.info("No data available for this sentiment category")
        return
    
    # 提取关键词
    positive_keywords = ['精彩', '棒', '好', '喜欢', '推荐', '震撼', '优秀', '完美', '值得', '惊喜']
    negative_keywords = ['失望', '差', '无聊', '烂', '浪费', '混乱', '糟糕', '失败', '拖沓', '看不懂']
    
    # 统计关键词出现次数
    pos_count = sum(filtered_df['comment'].str.contains('|'.join(positive_keywords)))
    neg_count = sum(filtered_df['comment'].str.contains('|'.join(negative_keywords)))
    
    # 计算百分比
    total = len(filtered_df)
    pos_percent = pos_count / total * 100 if total > 0 else 0
    neg_percent = neg_count / total * 100 if total > 0 else 0
    
    # 显示统计结果
    st.metric("Positive Keywords Mentions", f"{pos_count} ({pos_percent:.1f}%)")
    st.metric("Negative Keywords Mentions", f"{neg_count} ({neg_percent:.1f}%)")
    
    # 显示示例关键词
    st.write("**典型积极关键词**: " + ", ".join(positive_keywords[:5]))
    st.write("**典型消极关键词**: " + ", ".join(negative_keywords[:5]))

def analyze_sentiment_consistency(df):
    """分析评分与情感的一致性"""
    # 创建一致性矩阵
    consistency_matrix = []
    for rating in [1, 2, 3, 4, 5]:
        rating_df = df[df['rating'] == rating]
        row = []
        for sentiment in ['positive', 'neutral', 'negative']:
            count = len(rating_df[rating_df['sentiment'] == sentiment])
            row.append(count)
        consistency_matrix.append(row)
    
    return consistency_matrix

def calculate_consistency_stats(df):
    """计算一致性统计数据"""
    # 计算总体一致性
    consistent = 0
    for _, row in df.iterrows():
        if (row['rating'] >= 4 and row['sentiment'] == 'positive') or \
           (row['rating'] == 3 and row['sentiment'] == 'neutral') or \
           (row['rating'] <= 2 and row['sentiment'] == 'negative'):
            consistent += 1
    
    total = len(df)
    overall_consistency = consistent / total if total > 0 else 0
    inconsistent_count = total - consistent
    
    # 找出最不一致的评分
    rating_inconsistencies = {}
    for rating in [1, 2, 3, 4, 5]:
        rating_df = df[df['rating'] == rating]
        if len(rating_df) == 0:
            continue
            
        if rating >= 4:
            inconsistent = len(rating_df[rating_df['sentiment'] != 'positive'])
        elif rating == 3:
            inconsistent = len(rating_df[rating_df['sentiment'] != 'neutral'])
        else:
            inconsistent = len(rating_df[rating_df['sentiment'] != 'negative'])
            
        rating_inconsistencies[rating] = inconsistent / len(rating_df)
    
    most_inconsistent_rating = max(rating_inconsistencies, key=rating_inconsistencies.get) if rating_inconsistencies else 3
    
    return {
        'overall_consistency': overall_consistency,
        'inconsistent_count': inconsistent_count,
        'most_inconsistent_rating': most_inconsistent_rating
    }

def render(df, sentiment_threshold):
    st.header("😊 Sentiment Analysis")
    
    # 情感分析概览
    st.subheader("Sentiment Analysis Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        positive_count = len(df[df['sentiment'] == 'positive'])
        st.metric("Positive Reviews", f"{positive_count}", f"{positive_count/len(df)*100:.1f}%")
    
    with col2:
        neutral_count = len(df[df['sentiment'] == 'neutral'])
        st.metric("Neutral Reviews", f"{neutral_count}", f"{neutral_count/len(df)*100:.1f}%")
    
    with col3:
        negative_count = len(df[df['sentiment'] == 'negative'])
        st.metric("Negative Reviews", f"{negative_count}", f"{negative_count/len(df)*100:.1f}%")
    
    with col4:
        avg_sentiment = df['sentiment_score'].mean()
        st.metric("Average Sentiment Score", f"{avg_sentiment:.3f}")
    
    # 情感分布与评分关系
    st.subheader("Sentiment Distribution and Rating Relationship")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 情感分布饼图
        sentiment_counts = df['sentiment'].value_counts()
        fig_pie = px.pie(
            values=sentiment_counts.values,
            names=sentiment_counts.index,
            title="Sentiment Distribution Ratio",
            color=sentiment_counts.index,
            color_discrete_map={
                'positive': '#2ecc71',
                'neutral': '#f39c12', 
                'negative': '#e74c3c'
            }
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')

        st.plotly_chart(fig_pie, width='stretch', key="sentiment_pie_chart")
    
    with col2:
        # 评分-情感分布图
        fig_box = px.box(
            df, 
            x='rating', 
            y='sentiment_score',
            color='sentiment',
            title="Sentiment Score Distribution by Rating",
            labels={'rating': 'Rating', 'sentiment_score': 'Sentiment Score'},
            color_discrete_map={
                'positive': '#2ecc71',
                'neutral': '#f39c12',
                'negative': '#e74c3c'
            }
        )
        fig_box.update_layout(xaxis=dict(tickmode='linear', dtick=1))
        st.plotly_chart(fig_box, width='stretch', key="sentiment_box_chart")
    
    # 相关性分析
    st.subheader("Rating and Sentiment Correlation Analysis")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # 散点图
        correlation = df['rating'].corr(df['sentiment_score'])
        fig_scatter = px.scatter(
            df, 
            x='rating', 
            y='sentiment_score',
            color='sentiment',
            size='like',
            hover_data=['comment'],
            title=f"Rating vs Sentiment Score Scatter Plot (r = {correlation:.3f})",
            labels={'rating': 'Rating', 'sentiment_score': 'Sentiment Score'},
            color_discrete_map={
                'positive': '#2ecc71',
                'neutral': '#f39c12',
                'negative': '#e74c3c'
            }
        )
        
        # 添加趋势线
        try:
            z = np.polyfit(df['rating'], df['sentiment_score'], 1)
            p = np.poly1d(z)
            trend_x = np.array([1, 5])
            trend_y = p(trend_x)
            
            fig_scatter.add_trace(
                go.Scatter(
                    x=trend_x,
                    y=trend_y,
                    mode='lines',
                    name='Trend Line',
                    line=dict(color='red', dash='dash', width=3),
                    hoverinfo='skip'
                )
            )
        except Exception as e:
            st.warning(f"无法计算趋势线: {e}")
        
        st.plotly_chart(fig_scatter, width='stretch', key="correlation_scatter")
    
    with col2:
        st.metric("Pearson Correlation Coefficient", f"{correlation:.3f}")
        
        st.info(f"""
        **Correlation Interpretation:**
        - {'Strong positive correlation' if correlation > 0.7 else 'Moderate positive correlation' if correlation > 0.3 else 'Weak correlation'}
        - Higher ratings correspond to more positive sentiment
        - R² = {correlation**2:.3f}
        """)
        
        # 情感分数统计
        st.metric("Sentiment Score Std Dev", f"{df['sentiment_score'].std():.3f}")
        st.metric("Sentiment Score Median", f"{df['sentiment_score'].median():.3f}")
    
    # 高频词分析
    st.subheader("Review Content High-Frequency Word Analysis")
    
    sentiment_option = st.selectbox(
        "Select sentiment type to analyze high-frequency words:",
        ['全部评论', '积极评论', '中性评论', '消极评论'],
        key='high_freq_words_sentiment'
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 高频词条形图
        top_words = get_top_words(df, sentiment_option, top_n=15)
        if top_words:
            fig_bar = px.bar(
                x=[count for word, count in top_words],
                y=[word for word, count in top_words],
                orientation='h',
                title=f'{sentiment_option} - Top 15 High-Frequency Words',
                labels={'x': 'Occurrences', 'y': 'Keywords'},
                color=[count for word, count in top_words],
                color_continuous_scale='viridis'
            )
            st.plotly_chart(fig_bar, width='stretch', key=f"top_words_{sentiment_option}")
        else:
            st.info("No high-frequency word data available")
    
    with col2:
        # 情感关键词统计
        display_sentiment_keywords(df, sentiment_option)
    
    # 详细评论示例
    st.subheader("Review Example Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        sentiment_filter = st.selectbox(
            "Filter by sentiment:",
            ['All', 'Positive', 'Neutral', 'Negative'],
            key='comment_filter'
        )
    
    with col2:
        rating_filter = st.slider(
            "Filter by rating range:",
            min_value=1, max_value=5, value=(1, 5),
            key='rating_filter_slider'
        )
    
    # 筛选数据
    filtered_df = df[
        (df['rating'] >= rating_filter[0]) & 
        (df['rating'] <= rating_filter[1])
    ]
    
    if sentiment_filter != 'All':
        sentiment_map = {'Positive': 'positive', 'Neutral': 'neutral', 'Negative': 'negative'}
        filtered_df = filtered_df[filtered_df['sentiment'] == sentiment_map[sentiment_filter]]
    
    # 显示评论示例
    st.write(f"Found {len(filtered_df)} reviews matching criteria")
    
    if not filtered_df.empty:
        sample_comments = filtered_df[['rating', 'sentiment', 'sentiment_score', 'comment', 'like']].head(10)
        
        for idx, row in sample_comments.iterrows():
            with st.expander(f"Rating: {int(row['rating'])}⭐ | Sentiment: {row['sentiment']} | Score: {row['sentiment_score']:.3f} | Likes: {int(row['like'])}"):
                st.write(f"**Comment Content:** {row['comment']}")
                st.progress(row['sentiment_score'], text=f"Sentiment Intensity: {row['sentiment_score']:.3f}")
                
                # 显示情感分析结果
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    st.metric("Rating", int(row['rating']))
                with col_b:
                    st.metric("Sentiment Score", f"{row['sentiment_score']:.3f}")
                with col_c:
                    st.metric("Likes", int(row['like']))
    else:
        st.warning("No reviews found matching the criteria")
    
    # 情感一致性分析
    st.subheader("Rating and Sentiment Consistency Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 一致性热力图
        consistency_data = analyze_sentiment_consistency(df)
        fig_heatmap = px.imshow(
            consistency_data,
            title="Rating and Sentiment Consistency Heatmap",
            labels=dict(x="Sentiment", y="Rating", color="Number of Reviews"),
            aspect="auto",
            color_continuous_scale="Blues",
            text_auto=True,
            x=['positive', 'neutral', 'negative'],
            y=[1, 2, 3, 4, 5]
        )
        st.plotly_chart(fig_heatmap, width='stretch', key="consistency_heatmap")
    
    with col2:
        # 一致性统计
        consistency_stats = calculate_consistency_stats(df)
        st.metric("Overall Consistency", f"{consistency_stats['overall_consistency']:.1%}")
        st.metric("Inconsistent Reviews", f"{consistency_stats['inconsistent_count']} items")
        st.metric("Most Inconsistent Rating", f"Rating {consistency_stats['most_inconsistent_rating']}")
        
        st.info("""
        **Consistency Interpretation:**
        - Consistency = proportion of reviews where rating matches sentiment expression
        - High consistency indicates alignment between user ratings and textual expressions
        - Inconsistent reviews may reflect cases of saying one thing but meaning another
        """)
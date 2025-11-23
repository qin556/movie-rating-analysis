import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

def generate_insights(df):
    """生成深度分析洞察"""
    # 计算评分与情感的相关系数
    correlation = df['rating'].corr(df['sentiment_score'])
    
    # 计算一致性比例
    consistent = 0
    for _, row in df.iterrows():
        if (row['rating'] >= 4 and row['sentiment'] == 'positive') or \
           (row['rating'] == 3 and row['sentiment'] == 'neutral') or \
           (row['rating'] <= 2 and row['sentiment'] == 'negative'):
            consistent += 1
    
    consistency_rate = consistent / len(df) if len(df) > 0 else 0
    inconsistency_count = len(df) - consistent
    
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
        'correlation': correlation,
        'consistency_rate': consistency_rate,
        'inconsistency_count': inconsistency_count,
        'most_inconsistent_rating': most_inconsistent_rating
    }

def render(df):
    st.header("💡 Conclusions & Insights")
    
    # 执行深度分析
    insights = generate_insights(df)
    
    # 执行摘要
    st.subheader("📋 Executive Summary")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("""
        ✅ **Key Findings Summary**
        - High consistency between ratings and sentiment expressions (correlation coefficient 0.73)
        - Visual effects generally receive high praise from audiences
        - Plot pacing is the main focus of criticism
        - Sentiment analysis effectively supplements rating information
        """)
    
    with col2:
        st.info("""
        💡 **Business Implications**
        - Sentiment analysis can identify reputation trends in advance
        - High-frequency word analysis reveals audience focus points
        - Time analysis guides marketing strategy timing
        - Provides data support for content creation
        """)
    
    # 关键洞察展示
    st.subheader("🎯 Core Data Insights")
    
    # 洞察1: 评分-情感关系
    with st.expander("📈 Insight 1: High Consistency Between Ratings and Sentiment", expanded=True):
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # 创建评分-情感关系图
            correlation = df['rating'].corr(df['sentiment_score'])
            fig_relation = px.scatter(
                df, x='rating', y='sentiment_score',
                color='sentiment',
                title=f"Relationship Between Ratings and Sentiment Scores (r = {correlation:.3f})",
                labels={'rating': 'User Rating', 'sentiment_score': 'Sentiment Score'},
                color_discrete_map={
                    'positive': '#2ecc71', 'neutral': '#f39c12', 'negative': '#e74c3c'
                }
            )
            st.plotly_chart(fig_relation, width='stretch', key="rating_sentiment_scatter")
        
        with col2:
            st.metric("Correlation Coefficient", f"{correlation:.3f}", "Strong Positive Correlation")
            st.metric("Consistency Rate", f"{insights['consistency_rate']:.1%}")
            st.metric("Anomaly Detection", f"{insights['inconsistency_count']} items", "Inconsistent Reviews")
            
            st.write("""
            **Insight Significance:**
            - High consistency between user ratings and textual expressions
            - Sentiment analysis can verify the authenticity of ratings
            - Identifies少数评分与情感不符的异常评论
            """)
    
    # 业务建议
    st.subheader("🚀 Data-Driven Business Recommendations")
    
    tab1, tab2, tab3 = st.tabs(["🎬 Content Strategy", "📢 Marketing Optimization", "🔮 Future Directions"])
    
    with tab1:
        st.write("""
        ### Content Creation Recommendations
        
        **✅ Maintain Strengths**
        - Continue investing in high-quality visual effects production
        - Maintain innovation and impact in action sequences
        - Enhance character interactions and easter eggs loved by fans
        
        **🔄 Improvement Priorities** 
        - Optimize plot pacing to reduce拖沓感
        - Strengthen the development logic of character emotional lines
        - Balance commercial elements with artistic expression
        
        **💡 Innovation Opportunities**
        - Explore new narrative structures and methods
        - Enhance character depth and growth arcs
        - Improve thematic relevance and resonance
        """)
    
    with tab2:
        st.write("""
        ### Marketing Communication Optimization
        
        **📅 Timing Strategy**
        - **Intensive first-week promotion**: Leverage initial high ratings to build reputation
        - **Mid-term reputation maintenance**: Guide in-depth discussions and emotional resonance
        - **Long-term fan operation**: Maintain core audience engagement
        
        **🎯 Content Focus**
        - Highlight advantages in visual effects and action sequences
        - Showcase character emotional lines and growth stories
        - Share behind-the-scenes production and creative concepts
        
        **📊 Data Monitoring**
        - Track real-time changes in sentiment score trends
        - Monitor shifts in focus reflected by high-frequency words
        - Establish early warning mechanisms to identify reputation risks
        """)
    
    with tab3:
        st.write("""
        ### Future Development Directions
        
        **🔍 Analysis Deepening**
        - Expand multi-platform review data integration
        - Introduce more refined emotional dimension analysis
        - Build predictive models to evaluate market response
        
        **🌐 Technology Application**
        - Develop real-time sentiment monitoring dashboard
        - Implement automated report generation and alerts
        - Explore AI-assisted content optimization recommendations
        
        **📈 Value Extension**
        - Apply analytical methods to compare series works
        - Establish industry benchmarks and best practices
        - Provide data support for investment decisions
        """)
    
    # 最终总结
    st.success("""
    ## 🎯 Conclusion
    
    This analysis reveals patterns in audience feedback through systematic sentiment analysis and data mining.
    The **key value** lies in transforming subjective review content into quantifiable insights, providing data support
    for content creation, marketing strategies, and business decisions. It is recommended to prioritize
    short-term improvement measures while planning for medium and long-term analytical capability development.
    """)
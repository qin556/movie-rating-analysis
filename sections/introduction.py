import streamlit as st
import pandas as pd
def render(df):
    st.header("🎬 Project Introduction")
    
    st.markdown("""
    ## 📖 Project Overview
    
    This dashboard aims to conduct in-depth analysis of movie user review data, mining audiences' true emotions and opinions through natural language processing techniques.
    
    ### 🎯 Analysis Objectives
    
    1. **Sentiment Quantification**: Convert text reviews into quantifiable sentiment scores
    2. **Pattern Recognition**: Discover relationships between ratings and emotional expressions
    3. **Trend Analysis**: Track changes in review sentiment over time
    4. **Insight Mining**: Identify key points that audiences love and criticize
    
    ### 📊 Dataset Information
    
    - **Data Source**: Movie user review data
    - **Time Range**: During the 2023 movie release period
    - **Data Scale**: {} review records
    - **Included Fields**: User ID, rating, review content, number of likes, timestamp
    
    ### 🔍 Analysis Methods
    
    - **Sentiment Analysis**: Using SnowNLP library for Chinese text sentiment analysis
    - **Text Mining**: Keyword extraction and word frequency analysis
    - **Visualization Analysis**: Multi-dimensional data visualization display
    - **Correlation Analysis**: Exploring relationships between ratings, sentiment, and likes
    
    """.format(len(df)))
    
    # 关键指标概览
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Reviews", f"{len(df):,}")
    
    with col2:
        avg_rating = df['rating'].mean()
        st.metric("Average Rating", f"{avg_rating:.1f}")
    
    with col3:
        positive_ratio = len(df[df['sentiment'] == 'positive']) / len(df) * 100
        st.metric("Positive Review Ratio", f"{positive_ratio:.1f}%")
    
    with col4:
        avg_likes = df['like'].mean()
        st.metric("Average Likes", f"{avg_likes:.1f}")
    
    st.info("💡 **Tip**: Use the control panel on the left sidebar to adjust analysis parameters and filter data")
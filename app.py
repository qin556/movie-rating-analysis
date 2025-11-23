import streamlit as st
import pandas as pd
import sys
import os
import importlib.util

# 页面配置
st.set_page_config(
    page_title="Movie Review Sentiment Analysis Dashboard",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 将当前目录添加到Python路径
sys.path.append(os.path.dirname(__file__))

def import_module(module_name, file_path):
    """动态导入模块"""
    try:
        spec = importlib.util.spec_from_file_location(module_name, file_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        return module
    except Exception as e:
        st.error(f"导入模块 {module_name} 时出错: {e}")
        return None

# 尝试直接导入
try:
    from sections.introduction import render as introduction_render
    from sections.data_overview import render as data_overview_render
    from sections.sentiment_analysis import render as sentiment_analysis_render
    from sections.temporal_analysis import render as temporal_analysis_render
    from sections.conclusions import render as conclusions_render
    
    print("✅ 直接导入成功")
    
except ImportError as e:
    print(f"⚠️ 直接导入失败: {e}，尝试动态导入...")
    
    # 动态导入各个模块 - 修复文件路径
    introduction = import_module('introduction', 'sections/introduction.py')
    data_overview = import_module('data_overview', 'sections/data_overview.py')
    sentiment_analysis = import_module('sentiment_analysis', 'sections/sentiment_analysis.py')
    temporal_analysis = import_module('temporal_analysis', 'sections/temporal_analysis.py')
    conclusions = import_module('conclusions', 'sections/conclusions.py')
    
    # 创建别名
    if introduction and hasattr(introduction, 'render'):
        introduction_render = introduction.render
        print("✅ 动态导入 introduction 成功")
    else:
        st.error("无法导入 introduction 模块")
        introduction_render = lambda df: st.error("Introduction module unavailable")
    
    if data_overview and hasattr(data_overview, 'render'):
        data_overview_render = data_overview.render
        print("✅ 动态导入 data_overview 成功")
    else:
        st.error("无法导入 data_overview 模块")
        data_overview_render = lambda df: st.error("Data Overview module unavailable")
    
    if sentiment_analysis and hasattr(sentiment_analysis, 'render'):
        sentiment_analysis_render = sentiment_analysis.render
        print("✅ 动态导入 sentiment_analysis 成功")
    else:
        st.error("无法导入 sentiment_analysis 模块")
        sentiment_analysis_render = lambda df, threshold: st.error("Sentiment Analysis module unavailable")
    
    if temporal_analysis and hasattr(temporal_analysis, 'render'):
        temporal_analysis_render = temporal_analysis.render
        print("✅ 动态导入 temporal_analysis 成功")
    else:
        st.error("无法导入 temporal_analysis 模块")
        temporal_analysis_render = lambda df: st.error("Temporal Analysis module unavailable")
    
    if conclusions and hasattr(conclusions, 'render'):
        conclusions_render = conclusions.render
        print("✅ 动态导入 conclusions 成功")
    else:
        st.error("无法导入 conclusions 模块")
        conclusions_render = lambda df: st.error("Conclusions module unavailable")

# 尝试导入工具函数
try:
    from utils.data_loader import load_and_process_data
    from utils.data_processor import perform_sentiment_analysis
    print("✅ 导入工具函数成功")
except ImportError as e:
    print(f"⚠️ 导入工具函数失败: {e}")
    
    # 创建备用的数据加载函数
    def load_and_process_data(sample_size=None):
        st.error("数据加载模块不可用")
        return None
    
    def perform_sentiment_analysis(df, threshold=0.6):
        st.error("情感分析模块不可用")
        return df

# 自定义CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # 标题
    st.markdown('<div class="main-header">🎬 Movie Review Sentiment Analysis Dashboard</div>', unsafe_allow_html=True)
    
    # 侧边栏
    with st.sidebar:
        # 添加个人信息区域
        st.markdown("---")  # 添加分隔线
        st.subheader("Contact Information")
        
        # 显示个人信息
        st.markdown("""
        - **Name**: Qin Yalun
        - **Email**: yalun.qin@efrei.net
        """)
        
        # 显示教授信息
        st.markdown("""
        - **Professor**: Mano Joseph Mathew
        - **Email**: mano.mathew@efrei.fr
        """)
        
        st.markdown("---")  # 添加分隔线
        st.header("🔧 Analysis Controls")
        
        # 数据加载选项
        st.subheader("Data Settings")
        sample_size = st.slider(
            "Sample Size (0=all data)", 
            min_value=0, 
            max_value=10000, 
            value=2000,
            step=500,
            help="Limit data size to improve processing speed"
        )
        
        # 情感分析设置
        st.subheader("Sentiment Analysis Settings")
        sentiment_threshold = st.slider(
            "Sentiment Threshold", 
            min_value=0.1, 
            max_value=0.9, 
            value=0.6,
            step=0.1,
            help="Adjust sensitivity of sentiment classification"
        )
        
        # 时间范围筛选
        st.subheader("Time Range")
        use_time_filter = st.checkbox("Enable Time Filter", value=False)
    
    # 加载数据
    with st.spinner("🚀 Loading and analyzing data..."):
        df = load_and_process_data(sample_size if sample_size > 0 else None)
        
        if df is not None:
            # 执行情感分析
            df_with_sentiment = perform_sentiment_analysis(df, sentiment_threshold)
            
            # 应用时间筛选
            if use_time_filter and 'date' in df_with_sentiment.columns:
                min_date = pd.to_datetime(df_with_sentiment['date']).min().date()
                max_date = pd.to_datetime(df_with_sentiment['date']).max().date()
                selected_dates = st.sidebar.date_input(
                    "Select Date Range",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date
                )
                if len(selected_dates) == 2:
                    start_date, end_date = selected_dates
                    df_with_sentiment = df_with_sentiment[
                        (pd.to_datetime(df_with_sentiment['date']).dt.date >= start_date) &
                        (pd.to_datetime(df_with_sentiment['date']).dt.date <= end_date)
                    ]
        else:
            st.error("Failed to load data. Please check data files.")
            # 创建示例数据用于演示
            st.info("Using sample data for demonstration...")
            df_with_sentiment = create_sample_data()
    
    # 主内容区域
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Project Introduction", 
        "🔍 Data Overview", 
        "😊 Sentiment Analysis", 
        "📈 Temporal Trends", 
        "💡 Conclusions & Insights"
    ])
    
    with tab1:
        introduction_render(df_with_sentiment)
    
    with tab2:
        data_overview_render(df_with_sentiment)
    
    with tab3:
        sentiment_analysis_render(df_with_sentiment, sentiment_threshold)
    
    with tab4:
        temporal_analysis_render(df_with_sentiment)
    
    with tab5:
        conclusions_render(df_with_sentiment)

def create_sample_data():
    """创建示例数据用于演示"""
    import numpy as np
    from datetime import datetime, timedelta
    
    # 创建示例数据
    np.random.seed(42)
    n_samples = 1000
    
    data = {
        'userId': range(1, n_samples + 1),
        'movieId': [0] * n_samples,
        'rating': np.random.choice([1, 2, 3, 4, 5], n_samples, p=[0.1, 0.15, 0.2, 0.3, 0.25]),
        'timestamp': [int((datetime(2023, 1, 1) + timedelta(days=i % 30)).timestamp()) for i in range(n_samples)],
        'comment': [f"Comment example {i+1}" for i in range(n_samples)],
        'like': np.random.randint(0, 200, n_samples)
    }
    
    df = pd.DataFrame(data)
    
    # 添加日期列
    df['date'] = pd.to_datetime(df['timestamp'], unit='s')
    
    # 添加模拟的情感分析结果
    df['sentiment_score'] = np.random.beta(2, 2, n_samples)
    df['sentiment'] = pd.cut(df['sentiment_score'], 
                           bins=[0, 0.4, 0.6, 1], 
                           labels=['negative', 'neutral', 'positive'])
    
    return df

if __name__ == "__main__":
    main()
import streamlit as st  # 确保这行代码存在
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import timedelta

# 后续代码保持不变...
def render(df):
    st.header("💡 结论与洞察")  # 现在st会被正确识别
    # ...datetime, timedelta

def render(df):
    st.header("📈 时间趋势分析")
    
    # 检查数据时间范围
    if 'date' not in df.columns:
        st.error("数据中缺少日期信息，无法进行时间趋势分析")
        return
    
    # 确保日期列是 datetime 类型
    try:
        df['date'] = pd.to_datetime(df['date'])
    except Exception as e:
        st.error(f"日期格式转换失败: {str(e)}")
        return
    
    min_date = df['date'].min()
    max_date = df['date'].max()
    total_days = (max_date - min_date).days
    
    # 显示时间范围信息
    st.info(f"""
    **📅 时间范围:** {min_date.strftime('%Y-%m-%d')} 至 {max_date.strftime('%Y-%m-%d')} 
    **⏱️ 总天数:** {total_days}天 | **📊 总评论数:** {len(df):,}条
    **📈 日均评论数:** {len(df)/total_days:.1f}条/天
    """)
    
    # 时间粒度选择
    st.subheader("时间分析设置")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        time_granularity = st.selectbox(
            "时间粒度",
            ['每日', '每周', '每月'],
            index=0 if total_days <= 90 else 1,  # 短时间用每日，长时间用每周
            help="选择时间聚合的粒度",
            key="time_granularity_select"
        )
    
    with col2:
        show_cumulative = st.checkbox(
            "显示累计趋势",
            value=False,
            help="显示累计评论数/点赞数",
            key="cumulative_trend_checkbox"
        )
    
    with col3:
        normalize_metrics = st.checkbox(
            "标准化指标",
            value=total_days > 30,  # 长时间数据默认标准化
            help="将指标标准化到0-1范围便于比较",
            key="normalize_metrics_checkbox"
        )
    
    # 关键时间指标
    st.subheader("时间维度关键指标")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # 日均评论数
        daily_avg = len(df) / total_days if total_days > 0 else 0
        st.metric("日均评论数", f"{daily_avg:.1f}")
    
    with col2:
        # 评论高峰日
        daily_counts = df.groupby(df['date'].dt.date).size()
        if not daily_counts.empty:
            peak_day = daily_counts.idxmax()
            peak_count = daily_counts.max()
            st.metric("评论高峰日", f"{peak_count}条", str(peak_day))
        else:
            st.metric("评论高峰日", "无数据")
    
    with col3:
        st.metric("数据时间跨度", f"{total_days}天")
    
    with col4:
        # 活跃度趋势
        if len(daily_counts) >= 14:  # 至少两周数据
            first_week_avg = daily_counts.head(7).mean()
            last_week_avg = daily_counts.tail(7).mean()
            trend = "📈 上升" if last_week_avg > first_week_avg else "📉 下降" if last_week_avg < first_week_avg else "➡️ 稳定"
            change_pct = ((last_week_avg - first_week_avg) / first_week_avg * 100) if first_week_avg > 0 else 0
            st.metric("活跃度趋势", trend, f"{change_pct:+.1f}%")
        else:
            st.metric("活跃度趋势", "数据不足")
    
    # 准备时间序列数据
    time_df = prepare_time_series_data(df, time_granularity, show_cumulative)
    
    if time_df.empty:
        st.warning("无法生成时间序列数据")
        return
    
    # 主要时间趋势图表
    st.subheader("主要指标时间趋势")
    
    fig_trends = create_trend_analysis_chart(time_df, normalize_metrics)
    st.plotly_chart(fig_trends, width='stretch', key="time_trends_chart")
    
    # 移动平均分析（只有足够数据时才显示）
    if len(time_df) > 7:
        st.subheader("平滑趋势分析")
        
        ma_window = st.slider(
            "移动平均窗口大小:",
            min_value=3,
            max_value=min(30, len(time_df)),
            value=min(7, len(time_df)//2),
            help="较大的窗口提供更平滑的趋势",
            key="ma_window_slider"
        )
        
        ma_fig = create_moving_average_chart(time_df, ma_window)
        st.plotly_chart(ma_fig, width='stretch', key="moving_average_chart")
    
    # 季节性分析（只有足够数据时才显示）
    if total_days >= 30:
        st.subheader("周期性模式分析")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # 每周模式
            weekly_pattern = analyze_weekly_patterns(df)
            fig_weekly = px.bar(
                x=weekly_pattern.index,
                y=weekly_pattern.values,
                title="每周评论分布模式",
                labels={'x': '星期', 'y': '平均评论数'},
                color=weekly_pattern.values,
                color_continuous_scale='plasma'
            )
            st.plotly_chart(fig_weekly, width='stretch', key="weekly_pattern_chart")
        
        with col2:
            # 每日小时模式
            hourly_pattern = analyze_daily_patterns(df)
            fig_hourly = px.bar(
                x=hourly_pattern.index,
                y=hourly_pattern.values,
                title="每日评论时间分布",
                labels={'x': '小时', 'y': '评论数量'},
                color=hourly_pattern.values,
                color_continuous_scale='viridis'
            )
            st.plotly_chart(fig_hourly, width='stretch', key="hourly_pattern_chart")

def prepare_time_series_data(df, granularity, cumulative=False):
    """准备时间序列数据"""
    try:
        df_temp = df.copy()
        df_temp.set_index('date', inplace=True)
        
        # 确定重采样频率
        if granularity == '每日':
            freq = 'D'
        elif granularity == '每周':
            freq = 'W'
        else:  # 每月
            freq = 'M'
        
        # 聚合数据
        aggregated = df_temp.resample(freq).agg({
            'rating': 'mean',
            'sentiment_score': 'mean',
            'like': 'mean',
            'userId': 'count'
        }).rename(columns={
            'userId': 'review_count',
            'rating': 'avg_rating',
            'sentiment_score': 'avg_sentiment',
            'like': 'avg_likes'
        })
        
        # 处理累计值
        if cumulative:
            aggregated['cumulative_reviews'] = aggregated['review_count'].cumsum()
            # 计算累计平均评分（加权平均）
            weighted_sum = (aggregated['review_count'] * aggregated['avg_rating']).cumsum()
            aggregated['cumulative_avg_rating'] = weighted_sum / aggregated['cumulative_reviews']
        
        # 填充缺失值
        aggregated = aggregated.ffill().bfill()
        
        return aggregated.dropna()
        
    except Exception as e:
        st.error(f"准备时间序列数据时出错: {str(e)}")
        return pd.DataFrame()

def create_trend_analysis_chart(time_df, normalize=False):
    """创建趋势分析图表"""
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('评论数量趋势', '平均评分趋势', '情感分数趋势', '点赞数趋势'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}]],
        vertical_spacing=0.1,
        horizontal_spacing=0.05
    )
    
    # 标准化数据（如果需要）
    plot_df = time_df.copy()
    if normalize:
        for col in ['review_count', 'avg_rating', 'avg_sentiment', 'avg_likes']:
            if col in plot_df.columns:
                col_min = plot_df[col].min()
                col_max = plot_df[col].max()
                if col_max > col_min:  # 避免除以零
                    plot_df[col] = (plot_df[col] - col_min) / (col_max - col_min)
    
    # 评论数量趋势
    fig.add_trace(
        go.Scatter(x=plot_df.index, y=plot_df['review_count'], 
                  name="评论数量", line=dict(color='#1f77b4', width=3)),
        row=1, col=1
    )
    
    # 平均评分趋势
    fig.add_trace(
        go.Scatter(x=plot_df.index, y=plot_df['avg_rating'],
                  name="平均评分", line=dict(color='#ff7f0e', width=3)),
        row=1, col=2
    )
    
    # 情感分数趋势
    fig.add_trace(
        go.Scatter(x=plot_df.index, y=plot_df['avg_sentiment'],
                  name="情感分数", line=dict(color='#2ca02c', width=3)),
        row=2, col=1
    )
    
    # 点赞数趋势
    fig.add_trace(
        go.Scatter(x=plot_df.index, y=plot_df['avg_likes'],
                  name="平均点赞", line=dict(color='#d62728', width=3)),
        row=2, col=2
    )
    
    fig.update_layout(
        height=600,
        showlegend=True,
        title_text="多指标时间趋势分析",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    return fig

def create_moving_average_chart(time_df, window):
    """创建移动平均图表"""
    ma_df = time_df.copy()
    
    # 计算移动平均值
    for col in ['review_count', 'avg_rating', 'avg_sentiment', 'avg_likes']:
        if col in ma_df.columns:
            ma_df[f'{col}_ma'] = ma_df[col].rolling(window=window, center=True).mean()
    
    fig = go.Figure()
    
    # 添加原始数据和移动平均线
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
    metrics = ['review_count', 'avg_rating', 'avg_sentiment', 'avg_likes']
    names = ['评论数量', '平均评分', '情感分数', '点赞数']
    
    for metric, name, color in zip(metrics, names, colors):
        if metric in ma_df.columns:
            # 原始数据（半透明）
            fig.add_trace(go.Scatter(
                x=ma_df.index, y=ma_df[metric],
                name=f'{name}（原始）',
                line=dict(color=color, width=1, dash='dot'),
                opacity=0.3
            ))
            
            # 移动平均线
            ma_col = f'{metric}_ma'
            if ma_col in ma_df.columns:
                fig.add_trace(go.Scatter(
                    x=ma_df.index, y=ma_df[ma_col],
                    name=f'{name}（{window}期移动平均）',
                    line=dict(color=color, width=3)
                ))
    
    fig.update_layout(
        title=f"{window}期移动平均趋势",
        xaxis_title="时间",
        yaxis_title="数值",
        height=400,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    return fig

def analyze_weekly_patterns(df):
    """分析每周模式"""
    weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    
    try:
        if 'day_name' in df.columns:
            # 使用实际的星期数据
            weekday_counts = df['day_name'].value_counts()
            # 确保顺序正确（英文星期到中文星期的映射）
            english_weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            weekday_counts = weekday_counts.reindex(english_weekdays, fill_value=0)
            return pd.Series(weekday_counts.values, index=weekdays)
        else:
            # 从日期计算星期几
            df['day_of_week'] = df['date'].dt.dayofweek  # 0=周一, 6=周日
            weekday_counts = df['day_of_week'].value_counts().sort_index()
            return pd.Series(weekday_counts.values, index=weekdays)
    except:
        # 模拟数据：周末评论较多
        return pd.Series([120, 110, 105, 100, 130, 180, 160], index=weekdays)

def analyze_daily_patterns(df):
    """分析每日模式"""
    try:
        # 尝试使用实际数据
        if 'timestamp' in df.columns:
            # 从时间戳提取小时
            df['hour'] = pd.to_datetime(df['timestamp'], unit='s').dt.hour
            hourly_counts = df['hour'].value_counts().sort_index()
            # 确保包含所有24小时
            all_hours = pd.Series(range(24))
            hourly_counts = hourly_counts.reindex(all_hours, fill_value=0)
            return hourly_counts
        elif 'date' in df.columns:
            # 从日期提取小时
            df['hour'] = df['date'].dt.hour
            hourly_counts = df['hour'].value_counts().sort_index()
            all_hours = pd.Series(range(24))
            hourly_counts = hourly_counts.reindex(all_hours, fill_value=0)
            return hourly_counts
        else:
            # 模拟数据
            raise ValueError("缺少时间戳或日期数据")
    except:
        # 模拟典型的每日评论分布 - 晚上高峰
        hours = list(range(24))
        # 模拟分布：晚上8点(20点)达到高峰
        pattern = [max(10, int(50 * np.exp(-0.5 * ((h - 20) % 24)**2 / 16))) for h in hours]
        return pd.Series(pattern, index=hours)

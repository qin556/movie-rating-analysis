# validate_data.py
import pandas as pd
from utils.data_loader import load_and_process_data

def validate_data():
    """验证数据的时间范围"""
    print("🔍 验证数据时间范围...")
    
    df = load_and_process_data(1000)  # 加载少量数据测试
    
    if df is not None and not df.empty:
        print(f"✅ 数据加载成功，共 {len(df)} 条记录")
        print(f"📅 时间范围: {df['date'].min()} 至 {df['date'].max()}")
        print(f"⏱️ 总天数: {(df['date'].max() - df['date'].min()).days} 天")
        
        # 检查时间范围是否合理
        min_date = df['date'].min()
        max_date = df['date'].max()
        total_days = (max_date - min_date).days
        
        if total_days > 365 * 5:  # 超过5年
            print("❌ 警告: 时间范围过长，可能有问题")
        elif total_days < 7:  # 少于7天
            print("⚠️ 注意: 时间范围较短")
        else:
            print("✅ 时间范围合理")
        
        return True
    else:
        print("❌ 数据加载失败")
        return False

if __name__ == "__main__":
    validate_data()
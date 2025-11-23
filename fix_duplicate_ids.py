# fix_all_issues.py
import os
import shutil

def fix_file_names():
    """修复文件名问题"""
    sections_dir = 'sections'
    
    # 检查并重命名文件
    old_new_names = {
        '01_introduction.py': 'introduction.py',
        '02_data_overview.py': 'data_overview.py',
        '03_sentiment_analysis.py': 'sentiment_analysis.py',
        '04_temporal_analysis.py': 'temporal_analysis.py',
        '05_conclusions.py': 'conclusions.py'
    }
    
    for old_name, new_name in old_new_names.items():
        old_path = os.path.join(sections_dir, old_name)
        new_path = os.path.join(sections_dir, new_name)
        
        if os.path.exists(old_path) and not os.path.exists(new_path):
            os.rename(old_path, new_path)
            print(f"✅ 重命名: {old_name} -> {new_name}")
        elif os.path.exists(new_path):
            print(f"📁 文件已存在: {new_name}")
        else:
            print(f"❌ 文件不存在: {old_name}")

def check_file_structure():
    """检查文件结构"""
    required_files = {
        'sections/introduction.py',
        'sections/data_overview.py',
        'sections/sentiment_analysis.py',
        'sections/temporal_analysis.py',
        'sections/conclusions.py',
        'utils/data_loader.py',
        'utils/data_processor.py'
    }
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ 文件存在: {file_path}")
        else:
            print(f"❌ 文件缺失: {file_path}")

if __name__ == "__main__":
    print("🔧 开始修复文件问题...")
    fix_file_names()
    print("\n📁 检查文件结构...")
    check_file_structure()
    print("\n🎉 修复完成！")
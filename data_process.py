import pandas as pd
import os
import random

def sample_movie_ratings(input_path, output_path, samples_per_movie=1000):
    """
    从电影评分数据集中为每个电影随机选取指定数量的样本
    
    参数:
        input_path (str): 输入CSV文件路径
        output_path (str): 输出CSV文件路径
        samples_per_movie (int): 每个电影需要选取的样本数量
    """
    # 检查输入文件是否存在
    if not os.path.exists(input_path):
        print(f"错误：输入文件 {input_path} 不存在")
        return
    
    try:
        # 读取CSV文件
        print("正在读取数据文件...")
        df = pd.read_csv(input_path)
        
        # 检查必要的列是否存在
        required_columns = ['userId', 'movieId', 'rating', 'timestamp', 'comment', 'like']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            print(f"错误：缺少必要的列: {', '.join(missing_columns)}")
            return
        
        # 按movieId分组并随机采样
        print(f"正在为每个电影随机选取 {samples_per_movie} 条数据...")
        sampled_df = df.groupby('movieId').apply(
            lambda x: x.sample(n=min(samples_per_movie, len(x)), random_state=42)
        ).reset_index(drop=True)
        
        # 重置索引
        sampled_df = sampled_df.reset_index(drop=True)
        
        # 保存到输出文件
        sampled_df.to_csv(output_path, index=False)
        print(f"处理完成！结果已保存到 {output_path}")
        print(f"原始数据总行数: {len(df)}")
        print(f"采样后数据总行数: {len(sampled_df)}")
        print(f"包含的电影数量: {sampled_df['movieId'].nunique()}")
        
    except Exception as e:
        print(f"处理过程中出现错误: {str(e)}")

if __name__ == "__main__":
    # 定义文件路径
    input_csv = os.path.join("data", "movies.csv")
    output_csv = os.path.join("data", "movies_sampled.csv")
    
    # 创建data目录（如果不存在）
    os.makedirs("data", exist_ok=True)
    
    # 执行采样
    sample_movie_ratings(input_csv, output_csv, samples_per_movie=1000)
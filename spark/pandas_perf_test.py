import pandas as pd
import time


def main():
    print("===== Pandas单机性能测试 =====")
    start_time = time.time()

    # 1. 读取数据
    print("正在读取数据...")
    pdf = pd.read_csv("douban_movies.csv")
    read_time = time.time() - start_time
    print(f"数据读取完成，耗时: {read_time:.2f}秒")

    # 2. 数据清洗（与Spark版本完全一致）
    print("正在进行数据清洗...")
    clean_start = time.time()
    # 删除rating_score为空的行
    df_clean = pdf.dropna(subset=["rating_score"])
    # 用均值填充rating_count的缺失值
    mean_rc = df_clean["rating_count"].mean()
    if pd.notna(mean_rc):
        df_clean["rating_count"] = df_clean["rating_count"].fillna(round(mean_rc, 0))
    clean_time = time.time() - clean_start
    print(f"数据清洗完成，耗时: {clean_time:.2f}秒")

    # 3. 执行查询3：1990-2025年电影数量和平均评分趋势
    print("正在执行查询3...")
    query_start = time.time()
    # 过滤年份
    df_filtered = df_clean[(df_clean["year"] >= 1990) & (df_clean["year"] <= 2025)]
    # 分组统计
    result = df_filtered.groupby("year").agg(
        movie_count=("movie_id", "count"),
        avg_rating=("rating_score", "mean")
    ).reset_index()
    # 格式化结果
    result["release_year"] = result["year"].astype(int)
    result["avg_rating"] = result["avg_rating"].round(2)
    result = result[["release_year", "movie_count", "avg_rating"]].sort_values("release_year")

    query_time = time.time() - query_start
    print(f"查询3执行完成，耗时: {query_time:.2f}秒")

    # 4. 保存结果
    result.to_csv("pandas_query3_result.csv", index=False, encoding="utf-8-sig")

    total_time = time.time() - start_time
    print(f"\n===== Pandas测试总耗时: {total_time:.2f}秒 =====")

    # 写入时间记录文件
    with open("perf_results.txt", "a") as f:
        f.write(f"Pandas,{total_time:.2f}\n")


if __name__ == "__main__":
    main()
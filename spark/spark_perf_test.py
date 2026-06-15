from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, avg, round
import pandas as pd
import time
import os


def main():
    # 获取环境变量中的测试标识
    test_id = os.environ.get("TEST_ID", "spark_1exec")
    print(f"===== Spark性能测试 ({test_id}) =====")

    start_time = time.time()

    # 初始化SparkSession
    spark = SparkSession.builder.appName(f"SparkPerfTest_{test_id}").getOrCreate()

    # 1. 读取数据（与A-2完全一致）
    print("正在读取数据...")
    pdf = pd.read_csv("/opt/spark/work/douban_movies.csv")
    df = spark.createDataFrame(pdf)
    read_time = time.time() - start_time
    print(f"数据读取完成，耗时: {read_time:.2f}秒")

    # 2. 数据清洗（与A-2完全一致）
    print("正在进行数据清洗...")
    clean_start = time.time()
    df_clean = df.dropna(subset=["rating_score"])
    mean_rc = df_clean.select(avg("rating_count")).collect()[0][0]
    if mean_rc is not None:
        df_clean = df_clean.fillna({"rating_count": round(mean_rc, 0)})
    clean_time = time.time() - clean_start
    print(f"数据清洗完成，耗时: {clean_time:.2f}秒")

    # 创建临时视图
    df_clean.createOrReplaceTempView("movies")

    # 3. 执行查询3：1990-2025年电影数量和平均评分趋势
    print("正在执行查询3...")
    query_start = time.time()
    query3 = """
    SELECT 
        CAST(year AS INT) AS release_year,
        COUNT(*) AS movie_count,
        ROUND(AVG(rating_score), 2) AS avg_rating
    FROM movies
    WHERE year BETWEEN 1990 AND 2025
    GROUP BY release_year
    ORDER BY release_year
    """
    result = spark.sql(query3)
    # 触发Action并收集结果
    result_count = result.count()
    query_time = time.time() - query_start
    print(f"查询3执行完成，处理{result_count}条记录，耗时: {query_time:.2f}秒")

    # 4. 保存结果
    result.toPandas().to_csv(f"/opt/spark/work/{test_id}_query3_result.csv", index=False, encoding="utf-8-sig")

    total_time = time.time() - start_time
    print(f"\n===== {test_id}测试总耗时: {total_time:.2f}秒 =====")

    # 写入时间记录文件
    with open("/opt/spark/work/perf_results.txt", "a") as f:
        f.write(f"{test_id},{total_time:.2f}\n")

    spark.stop()


if __name__ == "__main__":
    main()
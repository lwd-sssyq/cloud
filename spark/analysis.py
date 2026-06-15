from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, avg, desc, rank, floor
import pandas as pd
import time

# 初始化SparkSession
spark = SparkSession.builder.appName("DoubanMovieAnalysis").getOrCreate()

# ======================
# Driver端用pandas读取本地CSV文件，转Spark DataFrame
# ======================
print("正在读取数据...")
pdf = pd.read_csv("/opt/spark/work/douban_movies.csv")
df = spark.createDataFrame(pdf)

# 复用你数据清洗的逻辑（确保分析数据和清洗后一致）
print("正在进行数据清洗...")
# 策略1: 删除rating_score为空的行
df_clean = df.dropna(subset=["rating_score"])
# 策略2: 用均值填充rating_count的缺失值
mean_rc = df_clean.select(avg("rating_count")).collect()[0][0]
if mean_rc is not None:
    df_clean = df_clean.fillna({"rating_count": round(mean_rc, 0)})

# 创建临时视图用于SQL查询
df_clean.createOrReplaceTempView("movies")
print("数据准备完成，开始执行查询...")

print("\n===== 查询1：按电影类型分组统计平均评分（GROUP BY聚合） =====")
query1 = """
SELECT 
    genres,
    COUNT(*) AS movie_count,
    ROUND(AVG(rating_score), 2) AS avg_rating
FROM movies
WHERE genres IS NOT NULL
GROUP BY genres
HAVING movie_count >= 100
ORDER BY avg_rating DESC
"""
result1 = spark.sql(query1)
result1.show(20, truncate=False)
result1.toPandas().to_csv("/opt/spark/work/query1_result.csv", index=False, encoding="utf-8-sig")

print("\n===== 查询2：评分最高的10部电影（ORDER BY Top-N） =====")
query2 = """
SELECT 
    title,
    rating_score,
    rating_count,
    CAST(year AS INT) AS release_year,
    genres
FROM movies
WHERE rating_score >= 9.0 AND rating_count >= 100000
ORDER BY rating_score DESC, rating_count DESC
LIMIT 10
"""
result2 = spark.sql(query2)
result2.show(truncate=False)
result2.toPandas().to_csv("/opt/spark/work/query2_result.csv", index=False, encoding="utf-8-sig")

print("\n===== 查询3：1990-2025年电影数量和平均评分趋势（时间维度分析） =====")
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
result3 = spark.sql(query3)
result3.show(40, truncate=False)
result3.toPandas().to_csv("/opt/spark/work/query3_result.csv", index=False, encoding="utf-8-sig")

print("\n===== 查询4：各年代评分最高的3种电影类型（窗口函数） =====")
query4 = """
WITH movie_decades AS (
    SELECT 
        genres,
        CONCAT(CAST(FLOOR(year/10)*10 AS STRING), 's') AS decade,
        AVG(rating_score) AS avg_rating
    FROM movies
    WHERE year BETWEEN 1990 AND 2025 AND genres IS NOT NULL
    GROUP BY decade, genres
),
-- 计算每个年代各类型的排名
ranked_genres AS (
    SELECT 
        decade,
        genres,
        ROUND(avg_rating, 2) AS avg_rating,
        RANK() OVER (PARTITION BY decade ORDER BY avg_rating DESC) AS rank
    FROM movie_decades
)
-- 在外层查询中过滤排名前3的类型
SELECT decade, genres, avg_rating, rank
FROM ranked_genres
WHERE rank <= 3
ORDER BY decade, rank
"""
result4 = spark.sql(query4)
result4.show(truncate=False)
result4.toPandas().to_csv("/opt/spark/work/query4_result.csv", index=False, encoding="utf-8-sig")

print("\n所有查询完成，结果已保存到PVC")
spark.stop()
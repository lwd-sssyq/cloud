from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, when, isnan, mean as spark_mean, round
import pandas as pd

spark = SparkSession.builder.appName("DataCleaning").getOrCreate()

# ====== 1. 用 pandas 在 Driver 端读取本地文件 ======
pdf = pd.read_csv("/opt/spark/work/douban_movies.csv")
df = spark.createDataFrame(pdf)

# 打印 Schema
print("===== Schema =====")
df.printSchema()

# 打印前5行
print("===== 前5行 =====")
df.show(5, truncate=False)

# 总行数
total = df.count()
print("总行数: %d" % total)

# ====== 2. 统计各字段缺失值比例 ======
print("===== 缺失值比例 =====")
missing_stats = df.select([
    (count(when(isnan(c) | col(c).isNull(), c)) / total).alias(c)
    for c in df.columns
])
missing_stats.show(truncate=False)

# ====== 3. 缺失值处理 ======
df_clean = df.dropna(subset=["rating_score"])
after_drop = df_clean.count()
print("删除评分缺失后行数: %d" % after_drop)

mean_rc = df_clean.select(spark_mean("rating_count")).collect()[0][0]
if mean_rc is not None:
    df_clean = df_clean.fillna({"rating_count": round(mean_rc, 0)})
    print("用均值 %.0f 填充了 rating_count 缺失值" % mean_rc)

# ====== 4. 清洗前后对比 ======
clean_count = df_clean.count()
print("清洗前行数: %d" % total)
print("清洗后行数: %d" % clean_count)
print("共删除了 %d 行" % (total - clean_count))

# 各字段基本统计信息
print("===== 基本统计信息 =====")
df_clean.describe().show(truncate=False)

spark.stop()

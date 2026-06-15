from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("WordCount").getOrCreate()

# 读取示例文本（未找到老师给的OBS路径，先写一个简单的本地测试，验证 Operator 能正常提交）
data = ["hello spark", "hello world", "spark is great", "hello hello"]
rdd = spark.sparkContext.parallelize(data)

word_counts = (
    rdd.flatMap(lambda line: line.split())
    .map(lambda word: (word, 1))
    .reduceByKey(lambda a, b: a + b)
    .sortBy(lambda x: x[1], ascending=False)
)

print("Word Count Result:")
for word, count in word_counts.collect():
    print(f"  {word}: {count}")

spark.stop()
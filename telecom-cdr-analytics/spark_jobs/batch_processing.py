from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum, count, hour, rank
from pyspark.sql.window import Window

def run_batch_processing():

    # Create Spark session
    spark = SparkSession.builder \
        .appName("TelecomCDRBatch") \
        .master("local[*]") \
        .config("spark.sql.shuffle.partitions", "8") \
        .getOrCreate()

    print("Spark Session Created")

    # Load fact table
    fact_df = spark.read.csv("data/processed/fact_cdr.csv", header=True, inferSchema=True)

    print("Data Loaded Successfully")

    revenue_df = fact_df.groupBy("caller_key") \
        .agg(sum("call_cost").alias("total_revenue")) \
        .orderBy(col("total_revenue").desc())

    revenue_df.show(5)

    window_spec = Window.orderBy(col("total_duration").desc())

    duration_df = fact_df.groupBy("caller_key") \
        .agg(sum("call_duration").alias("total_duration"))

    ranked_df = duration_df.withColumn(
        "rank",
        rank().over(window_spec)
    )

    ranked_df.filter(col("rank") <= 5).show()

    status_df = fact_df.groupBy("status") \
        .agg(count("*").alias("count"))

    status_df.show()

    revenue_pd = revenue_df.toPandas()
    revenue_pd.to_csv("data/processed/spark_revenue.csv", index=False)

    print("Batch Processing Completed Successfully")

    spark.stop()


if __name__ == "__main__":
    run_batch_processing()
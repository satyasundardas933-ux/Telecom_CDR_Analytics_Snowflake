import time
import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import sum, col

def run_streaming_simulation():

    spark = SparkSession.builder \
        .appName("TelecomCDRStreamingSimulation") \
        .master("local[*]") \
        .getOrCreate()

    spark.sparkContext.setLogLevel("ERROR")

    print("Streaming Simulation Started...\n")

    processed_files = set()

    while True:

        files = os.listdir("data/stream/")

        new_files = [f for f in files if f not in processed_files]

        for file in new_files:
            print(f"Processing file: {file}")

            df = spark.read.csv(
                f"data/stream/{file}",
                header=True,
                inferSchema=True
            )

            revenue_df = df.groupBy("caller_key") \
                .agg(sum("call_cost").alias("total_revenue")) \
                .orderBy(col("total_revenue").desc())

            revenue_df.show(5)

            processed_files.add(file)

        time.sleep(5)


if __name__ == "__main__":
    run_streaming_simulation()
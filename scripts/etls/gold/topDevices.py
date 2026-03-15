import os
import pandas as pd
from pyspark.sql import SparkSession, functions as fn

spark = SparkSession.builder.getOrCreate()

TARGET_URL = os.getenv("TARGET_URL")

DB_PROPERTIES = {
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASS"),
    "driver": "org.postgresql.Driver"
}

if not TARGET_URL or not DB_PROPERTIES:
    raise ValueError("Environment variables not properly loaded!")

# What are the most popular used devices for B2B customers (top 5)
def topDevices():
    print("Running topDevices ETL")

    webLogs = spark.read.jdbc(
        url = TARGET_URL,
        table = '(SELECT "user", user_agent FROM webLogsSilver) as logs',
        properties = DB_PROPERTIES)

    customers = spark.read.jdbc(
        url = TARGET_URL,
        table = "(SELECT * FROM customersSilver) as customers",
        properties = DB_PROPERTIES)

    # In scalable future, we could do this as udf, but now is efficient to keep it simple
    webLogs = webLogs.withColumn("uaLower", fn.lower("user_agent")) \
                     .withColumn("deviceType",
                        fn.when(fn.col("uaLower").rlike("mobi|android|iphone"), "mobile")
                            .when(fn.col("uaLower").rlike("tablet|ipad|book"), "tablet")
                            .when(fn.col("uaLower").rlike("windows|macintosh|linux"), "desktop")
                            .when(fn.col("uaLower").rlike("bot|crawler|spider|selenium"), "bot")
                            .otherwise("other")) 
    
    # We want to get for all accesses, the users which also are registered in our B2BModel, if not we discard them
    top5 = webLogs.join(customers, webLogs.user == customers.full_name, "inner") \
                  .groupBy("deviceType") \
                  .count() \
                  .orderBy(fn.col("count").desc()) \
                  .limit(5)
    
    top5.write.jdbc( # We will avoid conflicts by overwriting the rows in the table.
        url = TARGET_URL,
        table = "top5Devices",
        mode = "overwrite",
        properties = DB_PROPERTIES
    )

    dfPandas = top5.toPandas()

    outPath = "/opt/airflow/assets/outputs/top5Devices"

    dfPandas.to_csv(outPath, index = False)

    print(f"Top 5 devices successfully reported!")
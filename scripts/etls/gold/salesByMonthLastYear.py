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
def salesByMonth():
    print("Running salesByMonth ETL")
    
    orders = spark.read.jdbc(url = TARGET_URL, table = "ordersSilver", properties = DB_PROPERTIES)
    # NOTE: could be considered if info of total price was not in the order , along with
    #                            .join(orderItems, orders.id == orderItems.order_id) \

    #orderItems = spark.read.jdbc(url = TARGET_URL, table = "orderItemsSilver", properties = DB_PROPERTIES)

    lastYearOrders = orders.filter(fn.col("order_date") >= fn.add_months(fn.current_date(), -12)) \
                           .withColumn("monthYear", fn.date_format(fn.col("order_date"), "yyyy-MM")) \
                           .groupBy("monthYear") \
                           .agg(fn.round(fn.sum("total_cost"), 2).alias("total_revenue"))\
                           .orderBy(fn.desc("monthYear"))

    lastYearOrders.write.jdbc( # We will avoid conflicts by overwriting the rows in the table.
        url = TARGET_URL,
        table = "salesByMonth",
        mode = "overwrite",
        properties = DB_PROPERTIES
    )

    outPath = "/opt/airflow/assets/outputs/salesByMonth"

    lastYearOrders.toPandas().to_csv(outPath, index = False)

    print(f"Sales By Month for last year successfully reported!")
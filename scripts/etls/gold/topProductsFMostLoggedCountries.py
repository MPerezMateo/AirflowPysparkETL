import os
import geoip2.database
from pyspark.sql.types import StringType
from pyspark.sql import SparkSession, functions as fn
from pyspark import SparkFiles

class GeoIPLookup:
    _reader = None

    @classmethod
    def get_country(cls, ip):
        if not ip or ip.strip() in ["", "-", None]:
            return "Unavailable"
        
        if cls._reader is None:
            # Esto se ejecuta una vez por cada worker de Spark
            try:
                geo_path = SparkFiles.get("GeoLite2-Country.mmdb")
                cls._reader = geoip2.database.Reader(geo_path)
            except Exception as e:
                return f"Error Loading DB: {str(e)}"
        
        try:
            return cls._reader.country(ip).country.name
        except Exception as e:
            print(e)
            return f"{e}"
    
# What are the most popular products in the country from which most users log into
# 1 Get country for every weblog that is a login:
# 2 Filter to discard unavailable countries ip found
# 3 Aggregate and get top country.
# 4 Get all users from weblogs of that country:
# 5 Aggregate all orders that are ordered by those users.
# 6 Get all lines from that order and count the amount of products 
# 7 Get top products by overall count. 

def topCountries():
    
    spark = SparkSession.builder.getOrCreate()

    TARGET_URL = os.getenv("TARGET_URL")
    DB_PROPERTIES = {
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASS"),
        "driver": "org.postgresql.Driver"
    }

    spark.sparkContext.addFile("/opt/airflow/assets/inputs/GeoLite2-Country.mmdb")

    print("Running topDevices ETL")

    webLogs = spark.read.jdbc(url = TARGET_URL, table = "webLogsSilver", properties = DB_PROPERTIES)
    customers = spark.read.jdbc(url = TARGET_URL, table = "customersSilver", properties = DB_PROPERTIES)
    orders = spark.read.jdbc(url = TARGET_URL, table = "ordersSilver", properties = DB_PROPERTIES)
    orderItems = spark.read.jdbc(url = TARGET_URL, table = "order_itemsSilver", properties = DB_PROPERTIES)
    prods = spark.read.jdbc(url = TARGET_URL, table = "productsSilver", properties = DB_PROPERTIES)

    countryUdf = fn.udf(lambda x: GeoIPLookup.get_country(x), StringType())

    webLogsCountry = webLogs.withColumn("country", countryUdf(fn.col("ip"))).cache()
    webLogsCountry.select("ip", "country").show(5, truncate= False)

    topCountry =  webLogsCountry.filter(fn.col("path").contains("login")) \
                                .filter(~(fn.col("country").isin("Unavailable", "Unknown IP"))) \
                                .groupBy("country") \
                                .count() \
                                .orderBy(fn.desc("count")) \
                                .limit(1) \
                                .collect()[0]['country']
    
    if not topCountry:
        print("Error, not top country found")
        raise ValueError("Error, not top country found")
    
    print(f"Top Country found {topCountry}")

    usersFromThatCountry = webLogsCountry.filter(fn.col("country") == topCountry) \
                                         .select(fn.col("user")) \
                                         .distinct()
    
    topProductsFTC = usersFromThatCountry.join(customers, usersFromThatCountry.user == customers.full_name) \
                                         .join(orders, customers.id == orders.customer_id) \
                                         .join(orderItems, orderItems.order_id == orders.id) \
                                         .groupBy(orderItems.product_id) \
                                         .agg(fn.sum("quantity").alias("total_quantity")) \
                                         .join(prods, prods.id == orderItems.product_id)\
                                         .orderBy(fn.desc("total_quantity"))
    
    topProductsFTC.write.jdbc( # We will avoid conflicts by overwriting the rows in the table.
        url = TARGET_URL,
        table = "topProductsFromMostLoggedCountry",
        mode = "overwrite",
        properties = DB_PROPERTIES
    )

    outPath = "/opt/airflow/assets/outputs/topProductsFTC"

    topProductsFTC.toPandas().to_csv(outPath, index = False)

    print(f"Top products from most Logged country successfully reported!")
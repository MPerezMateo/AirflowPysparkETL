import os
from scripts.utils.logger import spark_log_event
from pyspark.sql import SparkSession
spark = SparkSession.builder.getOrCreate()

TARGET_URL = os.getenv("TARGET_URL")

DB_PROPERTIES = {
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASS"),
    "driver": "org.postgresql.Driver"
}

if not TARGET_URL or not DB_PROPERTIES:
    raise ValueError("Environment variables not properly loaded!")

@spark_log_event(log="bronzeIngest.log")
def marketingLeadETL(logger = None):
    print("Running marketingLeadETL")
    print("Running b2bETL")

    #csvPath = "assets/outputs/marketing_leads.csv"
    csvPath = "/opt/airflow/assets/outputs/marketing_leads.csv" # airflow referred
    
    df = spark.read \
              .option("header", True) \
              .option("inferSchema", True) \
              .csv(csvPath)

    df.write.jdbc( # We will avoid conflicts by overwriting the rows in the table.
        url = TARGET_URL,
        table = "marketingLeadsBronze",
        mode = "overwrite",
        properties = DB_PROPERTIES
    )
    print(f"Table marketingLeads successfully ingested!")
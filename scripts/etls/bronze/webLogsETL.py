import os
from scripts.utils.logger import spark_log_event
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

@spark_log_event(log="bronzeIngest.log")
def webLogsETL(logger = None):
    #LOG_PATH = "assets/outputs/webLogs.txt" # locally referred
    LOG_PATH = "/opt/airflow/assets/outputs/webLogs.txt" # airflow referred
    raw_df = spark.read.text(LOG_PATH)

    #Splitting pattern for each log row 
    logPattern = r'^(\S+) - (\S+) \[([\w:/]+\s[+\-]\d{4})\] "(\S+)\s+(\S+)\s+(\S+)" (\d{3}) (\d+|-) "([^"]*)" "([^"]*)"'

    # 3. Extract columns using the regex groups
    logs_df = raw_df.select(
        fn.regexp_extract('value', logPattern, 1).alias('ip'),
        fn.regexp_extract('value', logPattern, 2).alias('user'),
        fn.regexp_extract('value', logPattern, 3).alias('timestamp'),
        fn.regexp_extract('value', logPattern, 4).alias('method'),
        fn.regexp_extract('value', logPattern, 5).alias('path'),
        fn.regexp_extract('value', logPattern, 7).cast('int').alias('status_code'),
        fn.regexp_extract('value', logPattern, 8).cast('int').alias('size'),
        fn.regexp_extract('value', logPattern, 10).alias('user_agent')
    )
    
    logs_df.write.jdbc( # We will avoid conflicts by overwriting the rows in the table.
        url = TARGET_URL,
        table = "webLogsBronze",
        mode = "overwrite",
        properties = DB_PROPERTIES
    )
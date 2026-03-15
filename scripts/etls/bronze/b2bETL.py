import os
from scripts.utils.logger import spark_log_event

from pyspark.sql import SparkSession
spark = SparkSession.builder.getOrCreate()

ORIGIN_URL = os.getenv("SOURCE_URL")
TARGET_URL = os.getenv("TARGET_URL")

DB_PROPERTIES = {
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASS"),
    "driver": "org.postgresql.Driver"
}

if not ORIGIN_URL or not TARGET_URL or not DB_PROPERTIES:
    raise ValueError("Environment variables not properly loaded!")

@spark_log_event(log="bronzeIngest.log")
def b2bETL(logger = None):

    logger.info("Running b2bETL")
    print("Running b2bETL")

    try:
        tableDf = spark.read.jdbc(
            url = ORIGIN_URL,
            table = "(SELECT table_name FROM information_schema.tables WHERE table_schema = 'public') as tables",
            properties = DB_PROPERTIES
        )

        tableList = [row['table_name'] for row in tableDf.collect()]

        print(f"The following tables were detected in B2Borigin database {tableList}")
        logger.info(f"The following tables were detected in B2Borigin database {tableList}")

        for table in tableList:
            print(f"Ingesting table {table}")
            df = spark.read.jdbc(url = ORIGIN_URL, table = table, properties = DB_PROPERTIES)
            
            df.write.jdbc( # We will avoid conflicts by overwriting the rows in the table.
                url = TARGET_URL,
                table = f"{table}Bronze",
                mode = "overwrite",
                properties = DB_PROPERTIES
            )
            
            logger.info(f"Table {table}Bronze successfully ingested!")
            print(f"Table {table}Bronze successfully ingested!")
    except Exception as e:
        logger.error(f"Error occurred during b2bETL: {e}")

    print("All tables from B2B have been successfully ingested!")
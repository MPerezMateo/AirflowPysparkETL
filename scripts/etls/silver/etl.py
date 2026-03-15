import os
import re
from scripts.utils.dataQuality import curate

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

def etl():
    print("Running b2bETL")
    
    tableDf = spark.read.jdbc(
        url = TARGET_URL,
        table = "(SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND LOWER(table_name) LIKE '%bronze%') as tables",
        properties = DB_PROPERTIES )

    tableList = [row['table_name'] for row in tableDf.collect()]

    print(f"The following tables were detected in B2Borigin database {tableList}")

    for table in tableList:
        print(f"Curating table {table}")
        df = spark.read.jdbc(url = TARGET_URL, table = table, properties = DB_PROPERTIES)
        
        # In case more curating is necessary, we will use it in the curate function, not here
        curatedDf = curate(df)

        newTableName = re.sub(r'bronze', '', table, flags = re.IGNORECASE)
        if 'silver' not in newTableName.lower():
            newTableName += "Silver"

        curatedDf.write.jdbc( # We will avoid conflicts by overwriting the rows in the table.
            url = TARGET_URL,
            table = newTableName,
            mode = "overwrite",
            properties = DB_PROPERTIES )
        print(f"Table {newTableName} successfully curated!")

    print("All tables from B2B have been successfully ingested!")
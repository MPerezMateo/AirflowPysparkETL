# This file will contain all the functions that make validations and corrections over the different data types.from pyspark.sql import functions as fn
from pyspark.sql import functions as fn
from pyspark.sql.types import StringType, IntegerType, DoubleType, DateType, TimestampType, DecimalType

def cleanDate(colName, date_format="yyyy-MM-dd"):
    return fn.to_date(fn.col(colName), date_format)

def cleanCurrency(colName): # All currencies are decimal(18, 2)
    cleanCol = fn.regexp_replace(fn.col(colName), f"[^\d.-]", "")
    return cleanCol.cast("decimal(18,2)")

def cleanInteger(colName):
    cleanCol = fn.regexp_replace(fn.col(colName), f"[$,]", "")
    return cleanCol.cast(IntegerType())

def cleanString(colName, cap = False): #We remove doubleSpaces and we trim
    colRef = fn.trim(fn.col(colName))
    colRef = fn.regexp_replace(colRef, f"\s+", " ")
    if cap:
        return fn.initcap(colRef)
    return fn.lower(colRef)

def cleanTimestamp(colName):
    return fn.to_timestamp(fn.col(colName))

def cleanInteger(colName):
    return fn.to_timestamp(fn.col(colName))

def curate(df):
    try:
        for field in df.schema.fields:
            colName = field.name
            dType = field.dataType
            print(f"Processing column {colName} of type {dType}")

        if isinstance(dType, StringType):
            caps = "name" in colName.lower() # Todo: we can define a more complex set of "like" rules to specify if its capitalized or not
            df = df.withColumn(colName, cleanString(colName, caps))
        
        elif isinstance(dType, (DoubleType, DecimalType)):
            df = df.withColumn(colName, cleanCurrency(colName))

        elif isinstance(dType, DateType):
            df = df.withColumn(colName, cleanDate(colName))

        elif isinstance(dType, TimestampType):
            df = df.withColumn(colName, cleanTimestamp(colName))

        else:
            print(f"Column {colName} of type {dType} is not considered for cleaning, will be ignored")

        return df
    except Exception as e:
        print("Error occurred during column curation.")
        print(e)
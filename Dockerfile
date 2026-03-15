# Official Airflow image
FROM apache/airflow:2.7.1-python3.10

USER root

# 1. Java, system dependencies, and others
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    openjdk-11-jdk \
    wget \
    curl \
    ca-certificates \
    procps && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# 2. Environment Vars
ENV JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
ENV SPARK_HOME=/opt/spark
ENV PATH="$SPARK_HOME/bin:$PATH"

# 3. Download and installation of Spark 3.5.0
RUN wget https://dlcdn.apache.org/spark/spark-3.5.0/spark-3.5.0-bin-hadoop3.tgz || \
    wget https://archive.apache.org/dist/spark/spark-3.5.0/spark-3.5.0-bin-hadoop3.tgz && \
    tar -xzf spark-3.5.0-bin-hadoop3.tgz && \
    mv spark-3.5.0-bin-hadoop3 /opt/spark && \
    rm spark-3.5.0-bin-hadoop3.tgz

# 4. Postgres's Driver JDBC
RUN curl -sS https://jdbc.postgresql.org/download/postgresql-42.6.0.jar -o /opt/spark/jars/postgresql-42.6.0.jar

USER airflow

# 5. Python Libs
RUN pip install --no-cache-dir \
    pyspark==3.5.0 \
    pandas \
    openpyxl \
    psycopg2-binary \
    faker \
    faker_food \
    geoip2
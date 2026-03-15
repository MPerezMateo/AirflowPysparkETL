from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
# Importas tus funciones de ETL actuales
from scripts.etls.bronze.b2bETL import b2bETL
from scripts.etls.bronze.marketingLeadETL import marketingLeadETL
from scripts.etls.bronze.webLogsETL import webLogsETL

from scripts.etls.silver.etl import etl

from scripts.etls.gold.topDevices import topDevices
from scripts.etls.gold.topProductsFMostLoggedCountries import topCountries
from scripts.etls.gold.salesByMonthLastYear import salesByMonth

default_args = {
    'owner': 'miguel',
    'depends_on_past': False,
    'retries': 0,
}

with DAG(
    'mainEtl',
    default_args=default_args,
    schedule_interval=None,
    start_date = datetime(2026, 1, 1),
    tags = ["manual"]
) as dag:

    t_mkt_bronze = PythonOperator(task_id='mkt_bronze', python_callable=marketingLeadETL)
    t_b2b_bronze = PythonOperator(task_id='b2b_bronze', python_callable=b2bETL)
    t_wbl_bronze = PythonOperator(task_id='wbl_bronze', python_callable=webLogsETL)
    
    t_etl_silver = PythonOperator(task_id='etl_silver', python_callable=etl)
    
    t_topdev_gold = PythonOperator(task_id='topdev_gold', python_callable=topDevices)
    t_topcoun_gold = PythonOperator(task_id='topcoun_gold', python_callable=topCountries)
    t_salesmonth_gold = PythonOperator(task_id='salesmonth_gold', python_callable=salesByMonth)

    [t_mkt_bronze, t_b2b_bronze, t_wbl_bronze] >> t_etl_silver
    
    t_etl_silver >> [ t_topdev_gold, t_topcoun_gold, t_salesmonth_gold ]
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.etl_jobs import run_transform, run_mysql_load, run_bq_load, run_quality_checks


default_args = {
    'owner': 'musa_demir',
    'depends_on_past': False,
    'email_on_failure': True,
    'email_on_retry': False,
    'email': ['musa.demir@enuygun.com'],
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
    'retry_exponential_backoff': True,   
    'execution_timeout': timedelta(hours=2),
}


with DAG(
    dag_id='weg_funnel_etl_daily',
    default_args=default_args,
    description='OTA funnel loglari icin gunluk ETL pipeline - GCS -> BigQuery & MySQL',
    schedule_interval='@daily',
    start_date=datetime(2025, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=['etl', 'mysql', 'bigquery', 'funnel', 'production'],
) as dag:

    t1_transform = PythonOperator(
        task_id='extract_and_transform',
        python_callable=run_transform,
    )

    t2_quality_check = PythonOperator(
        task_id='quality_checks',
        python_callable=run_quality_checks,
    )

    t3_load_mysql = PythonOperator(
        task_id='load_to_mysql',
        python_callable=run_mysql_load,
    )

    t4_load_bq = PythonOperator(
        task_id='load_to_bigquery',
        python_callable=run_bq_load,
    )

    t1_transform >> t2_quality_check >> [t3_load_mysql, t4_load_bq]
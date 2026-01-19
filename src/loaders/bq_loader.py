from google.cloud import bigquery
import pandas as pd
import os
import logging
from typing import List
from dotenv import load_dotenv

from src.loaders.base_loader import BaseLoader

load_dotenv()
logger = logging.getLogger(__name__)


class BigQueryLoader(BaseLoader):
    
    def __init__(self, project_id: str = None, dataset_id: str = None):
        self.client = bigquery.Client(project=project_id)
        self.dataset_id = dataset_id or os.getenv('BQ_DATASET', 'weg_dataset')
        logger.info(f"BigQueryLoader baslatildi: {self.dataset_id}")

    def load(self, df: pd.DataFrame, table_name: str, schema: dict) -> None:
        if df.empty:
            logger.warning(f" {table_name}: DataFrame bos, BigQuery yuklemesi atlaniyor")
            return

        logger.info(f" BigQuery: {table_name} tablosuna {len(df)} satir yukleniyor...")

        table_id = f"{self.client.project}.{self.dataset_id}.{table_name}"
        staging_table_id = f"{self.client.project}.{self.dataset_id}.staging_{table_name}"

        job_config = bigquery.LoadJobConfig(
            write_disposition="WRITE_TRUNCATE",
            schema=schema.get('bq_schema'),
        )
        
        try:
            job = self.client.load_table_from_dataframe(
                df, staging_table_id, job_config=job_config
            )
            job.result()
            logger.info(f"   ↳ Staging tablosuna yuklendi: {staging_table_id}")
            
            self._ensure_target_table_exists(table_id, staging_table_id, schema)
            
            self._run_merge_query(table_id, staging_table_id, schema['pk'], list(df.columns))
            
            logger.info(f"BigQuery {table_name} yuklemesi (MERGE) tamamlandi")
            
        except Exception as e:
            logger.error(f"BigQuery Hatasi ({table_name}): {e}")
            raise

    def _ensure_target_table_exists(
        self, 
        target_table: str, 
        staging_table: str, 
        schema: dict
    ) -> None:
        try:
            self.client.get_table(target_table)
            logger.debug(f"Hedef tablo mevcut: {target_table}")
        except Exception:
            logger.info("Hedef tablo olusturuluyor...")
            create_sql = f"""
                CREATE TABLE `{target_table}` AS
                SELECT * FROM `{staging_table}` WHERE 1=0
            """
            self.client.query(create_sql).result()

    def _run_merge_query(
        self, 
        target_table: str, 
        staging_table: str, 
        pk: str, 
        columns: List[str]
    ) -> None:
        update_set = ", ".join([f"T.{col} = S.{col}" for col in columns if col != pk])
        
        cols_str = ", ".join(columns)
        vals_str = ", ".join([f"S.{col}" for col in columns])

        sql = f"""
            MERGE `{target_table}` T
            USING `{staging_table}` S
            ON T.{pk} = S.{pk}
            WHEN MATCHED THEN
                UPDATE SET {update_set}
            WHEN NOT MATCHED THEN
                INSERT ({cols_str}) VALUES ({vals_str})
        """
        
        query_job = self.client.query(sql)
        query_job.result()
        logger.info("MERGE sorgusu basariyla calistirildi")
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text, inspect
import os
import logging
from typing import Dict, Any, List
from dotenv import load_dotenv

from src.loaders.base_loader import BaseLoader

load_dotenv()
logger = logging.getLogger(__name__)


class MySQLLoader(BaseLoader):
    
    def __init__(
        self, 
        host: str = None, 
        port: str = None, 
        user: str = None,
        password: str = None,
        database: str = None,
        chunk_size: int = 2000
    ):
        self.host = host or os.getenv('MYSQL_HOST', 'localhost')
        self.port = port or os.getenv('MYSQL_PORT', '3307')
        self.user = user or os.getenv('MYSQL_USER', 'etl_user')
        self.password = password or os.getenv('MYSQL_PASSWORD', 'etl_password')
        self.database = database or os.getenv('MYSQL_DB', 'travel_funnel')
        self.chunk_size = chunk_size
        
        connection_string = (
            f"mysql+pymysql://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.database}"
        )
        self.engine = create_engine(connection_string)
        logger.info(f"MySQLLoader baslatildi: {self.host}:{self.port}/{self.database}")

    def load(self, df: pd.DataFrame, table_name: str, schema: dict) -> None:
        if df.empty:
            logger.warning(f"{table_name}: DataFrame bos, MySQL yuklemesi atlaniyor")
            return

        logger.info(f"MySQL: {table_name} tablosuna {len(df)} satir yukleniyor...")

        self._ensure_table_exists(table_name, df, schema['pk'])

        df_clean = df.astype(object).where(pd.notnull(df), None)

        with self.engine.begin() as conn:
            self._upsert_data(conn, df_clean, table_name, schema)
            
        logger.info(f"MySQL {table_name} yuklemesi tamamlandi")

    def _ensure_table_exists(self, table_name: str, df: pd.DataFrame, pk: str) -> None:
        inspector = inspect(self.engine)
        if not inspector.has_table(table_name):
            logger.info(f"Tablo olusturuluyor: {table_name}")
            with self.engine.begin() as conn:
                df.head(0).to_sql(table_name, conn, if_exists='replace', index=False)
                
                try:
                    conn.execute(text(f"ALTER TABLE {table_name} ADD PRIMARY KEY (`{pk}`);"))
                    logger.info(f"Primary key eklendi: {pk}")
                except Exception as e:
                    logger.warning(f"PK eklenemedi (zaten mevcut olabilir): {e}")

    def _upsert_data(
        self, 
        conn, 
        df: pd.DataFrame, 
        table_name: str, 
        schema: dict
    ) -> None:
        pk = schema['pk']
        columns = list(df.columns)
        
        cols_str = ", ".join([f"`{c}`" for c in columns])
        vals_str = ", ".join([f":{c}" for c in columns])
        
        update_clauses = [f"`{c}`=VALUES(`{c}`)" for c in columns if c != pk]
        update_str = ", ".join(update_clauses)
        
        sql = text(f"""
            INSERT INTO {table_name} ({cols_str}) 
            VALUES ({vals_str})
            ON DUPLICATE KEY UPDATE {update_str}
        """)
        
        total_rows = len(df)
        for i in range(0, total_rows, self.chunk_size):
            chunk = df.iloc[i:i + self.chunk_size]
            chunk_data = chunk.to_dict(orient='records')
            
            conn.execute(sql, chunk_data)
            
            processed = min(i + self.chunk_size, total_rows)
            if processed % 10000 == 0 or processed == total_rows:
                logger.info(f"{processed}/{total_rows} satir islendi")
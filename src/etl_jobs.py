import pandas as pd
import os
import logging
from typing import Tuple

from src.transformers.funnel_transformer import FunnelTransformer
from src.loaders.mysql_loader import MySQLLoader
from src.readers.gcs_reader import GCSReader, LocalReader
from src.utils.quality_checks import DataQuality
from src.models.schemas import USER_SCHEMA, HOTEL_SCHEMA, FUNNEL_SCHEMA

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

try:
    from src.loaders.bq_loader import BigQueryLoader
except ImportError:
    BigQueryLoader = None
    logger.warning("BigQueryLoader bulunamadi - google-cloud-bigquery yuklu degil")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_PATH = os.getenv('RAW_DATA_PATH', os.path.join(BASE_DIR, 'data', 'case_data.parquet.gzip'))
STAGING_DIR = os.path.join(BASE_DIR, 'staging_data')

os.makedirs(STAGING_DIR, exist_ok=True)


def run_transform(*args, **kwargs) -> None:
    logger.info("Donusum basliyor...")
    
    if RAW_DATA_PATH.startswith('gs://'):
        reader = GCSReader()
    else:
        reader = LocalReader()
    
    df = reader.read(RAW_DATA_PATH)
    logger.info(f"Ham veriden {len(df)} satir okundu")
    
    transformer = FunnelTransformer(df)
    dim_users, dim_hotels, fact_funnel = transformer.transform()
    
    logger.info(f"Donusum: dim_users={len(dim_users)}, dim_hotels={len(dim_hotels)}, fact_funnel={len(fact_funnel)}")
    
    logger.info("🔍 Veri kalitesi kontrolleri yapiliyor...")
    
    DataQuality.run_all_checks(
        dim_users, 
        'dim_users', 
        USER_SCHEMA['pk'], 
        USER_SCHEMA['columns']
    )
    
    DataQuality.run_all_checks(
        dim_hotels, 
        'dim_hotels', 
        HOTEL_SCHEMA['pk'], 
        HOTEL_SCHEMA['columns']
    )
    
    DataQuality.run_all_checks(
        fact_funnel, 
        'fact_funnel', 
        FUNNEL_SCHEMA['pk'], 
        [c for c in FUNNEL_SCHEMA['columns'] if c in fact_funnel.columns]
    )
    
    dim_users.to_parquet(os.path.join(STAGING_DIR, 'dim_users.parquet'))
    dim_hotels.to_parquet(os.path.join(STAGING_DIR, 'dim_hotels.parquet'))
    fact_funnel.to_parquet(os.path.join(STAGING_DIR, 'fact_funnel.parquet'))
    
    logger.info("Donusum tamamlandi. Dosyalar staging_data/ klasorune kaydedildi.")


def run_mysql_load(**kwargs) -> None:
    logger.info("MySQL yuklemesi basliyor...")
    
    dim_users = pd.read_parquet(os.path.join(STAGING_DIR, 'dim_users.parquet'))
    dim_hotels = pd.read_parquet(os.path.join(STAGING_DIR, 'dim_hotels.parquet'))
    fact_funnel = pd.read_parquet(os.path.join(STAGING_DIR, 'fact_funnel.parquet'))
    
    loader = MySQLLoader()
    
    loader.load(dim_users, USER_SCHEMA['table_name'], USER_SCHEMA)
    loader.load(dim_hotels, HOTEL_SCHEMA['table_name'], HOTEL_SCHEMA)
    loader.load(fact_funnel, FUNNEL_SCHEMA['table_name'], FUNNEL_SCHEMA)
    
    logger.info("MySQL yuklemesi tamamlandi.")


def run_bq_load(**kwargs) -> None:
    logger.info("BigQuery yuklemesi basliyor...")
    
    if BigQueryLoader is None:
        logger.warning("BigQueryLoader bulunamadi, atlaniyor...")
        return

    dim_users = pd.read_parquet(os.path.join(STAGING_DIR, 'dim_users.parquet'))
    dim_hotels = pd.read_parquet(os.path.join(STAGING_DIR, 'dim_hotels.parquet'))
    fact_funnel = pd.read_parquet(os.path.join(STAGING_DIR, 'fact_funnel.parquet'))
    
    loader = BigQueryLoader()
    
    loader.load(dim_users, USER_SCHEMA['table_name'], USER_SCHEMA)
    loader.load(dim_hotels, HOTEL_SCHEMA['table_name'], HOTEL_SCHEMA)
    loader.load(fact_funnel, FUNNEL_SCHEMA['table_name'], FUNNEL_SCHEMA)
    
    logger.info("BigQuery yuklemesi tamamlandi.")


def run_quality_checks(**kwargs) -> None:
    logger.info("Bagimsiz kalite kontrolleri calistiriliyor...")
    
    dim_users = pd.read_parquet(os.path.join(STAGING_DIR, 'dim_users.parquet'))
    dim_hotels = pd.read_parquet(os.path.join(STAGING_DIR, 'dim_hotels.parquet'))
    fact_funnel = pd.read_parquet(os.path.join(STAGING_DIR, 'fact_funnel.parquet'))
    
    DataQuality.run_all_checks(dim_users, 'dim_users', USER_SCHEMA['pk'], USER_SCHEMA['columns'])
    DataQuality.run_all_checks(dim_hotels, 'dim_hotels', HOTEL_SCHEMA['pk'], HOTEL_SCHEMA['columns'])
    DataQuality.run_all_checks(
        fact_funnel, 
        'fact_funnel', 
        FUNNEL_SCHEMA['pk'], 
        [c for c in FUNNEL_SCHEMA['columns'] if c in fact_funnel.columns]
    )
    
    logger.info("Tum kalite kontrolleri basarili.")
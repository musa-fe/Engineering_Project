import pandas as pd
import os
import logging
from abc import ABC, abstractmethod
from typing import Optional

logger = logging.getLogger(__name__)


class BaseReader(ABC):
    
    @abstractmethod
    def read(self, path: str) -> pd.DataFrame:
        pass


class GCSReader(BaseReader):
    
    def __init__(self, project_id: Optional[str] = None):
        self.project_id = project_id or os.getenv('GCP_PROJECT_ID')
    
    def read(self, path: str) -> pd.DataFrame:
        logger.info(f"Veri okunuyor: {path}")
        
        try:
            if path.startswith('gs://'):
                df = pd.read_parquet(path)
                logger.info(f"GCS'den {len(df)} satir yuklendi")
            else:
                if not os.path.exists(path):
                    raise FileNotFoundError(f"Dosya bulunamadi: {path}")
                df = pd.read_parquet(path)
                logger.info(f"Lokal dosyadan {len(df)} satir yuklendi")
            
            return df
            
        except Exception as e:
            logger.error(f"Dosya okuma hatasi: {path}. Hata: {e}")
            raise

    def read_daily_partition(self, base_path: str, date: str) -> pd.DataFrame:
        partition_path = f"{base_path}/date={date}/"
        logger.info(f"Gunluk partisyon okunuyor: {partition_path}")
        return self.read(partition_path)


class LocalReader(BaseReader):
    
    def read(self, path: str) -> pd.DataFrame:
        logger.info(f"Lokal dosya okunuyor: {path}")
        
        if not os.path.exists(path):
            raise FileNotFoundError(f"Dosya bulunamadi: {path}")
        
        df = pd.read_parquet(path)
        logger.info(f"{len(df)} satir yuklendi")
        return df

import pandas as pd
import logging
from typing import List

logger = logging.getLogger(__name__)


class DataQuality:
    
    @staticmethod
    def check_nulls(df: pd.DataFrame, critical_columns: List[str], table_name: str) -> bool:
        for col in critical_columns:
            if col not in df.columns:
                logger.warning(f"'{col}' kolonu {table_name} tablosunda bulunamadi, atlaniyor")
                continue
                
            null_count = df[col].isnull().sum()
            if null_count > 0:
                raise ValueError(
                    f"VERI KALITESI HATASI: {table_name} tablosunda '{col}' kolonunda "
                    f"{null_count} adet bos deger var!"
                )
        
        logger.info(f"{table_name}: NULL kontrolu basarili")
        return True

    @staticmethod
    def check_duplicates(df: pd.DataFrame, subset_cols: List[str], table_name: str) -> bool:
        dup_count = df.duplicated(subset=subset_cols).sum()
        if dup_count > 0:
            raise ValueError(
                f"VERI KALITESI HATASI: {table_name} tablosunda {dup_count} "
                f"adet cift kayit var!"
            )
        
        logger.info(f"{table_name}: Duplicate kontrolu basarili")
        return True

    @staticmethod
    def validate_schema(
        df: pd.DataFrame, 
        expected_columns: List[str], 
        table_name: str,
        strict: bool = False
    ) -> bool:
        df_columns = set(df.columns)
        expected = set(expected_columns)
        
        missing = expected - df_columns
        if missing:
            raise ValueError(
                f"SEMA HATASI: {table_name} tablosunda eksik kolonlar: {missing}"
            )
        
        if strict:
            extra = df_columns - expected
            if extra:
                raise ValueError(
                    f"SEMA HATASI: {table_name} tablosunda beklenmeyen kolonlar: {extra}"
                )
        
        logger.info(f"{table_name}: Sema dogrulamasi basarili")
        return True

    @staticmethod
    def run_all_checks(
        df: pd.DataFrame,
        table_name: str,
        pk_column: str,
        expected_columns: List[str]
    ) -> bool:
        DataQuality.validate_schema(df, expected_columns, table_name)
        DataQuality.check_nulls(df, [pk_column], table_name)
        DataQuality.check_duplicates(df, [pk_column], table_name)
        
        logger.info(f"{table_name}: Tum kalite kontrolleri basarili")
        return True
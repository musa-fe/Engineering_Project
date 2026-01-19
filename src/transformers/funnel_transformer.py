import pandas as pd
import numpy as np
import logging
from typing import Tuple

from src.models.schemas import USER_SCHEMA, HOTEL_SCHEMA, FUNNEL_SCHEMA

logger = logging.getLogger(__name__)


class FunnelTransformer:
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        logger.info(f"FunnelTransformer baslatildi: {len(df)} satir")
    
    def transform(self) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        logger.info("Donusum basliyor...")
        
        self._normalize_strings()
        self._cast_types()
        
        users_df = self._extract_users()
        hotels_df = self._extract_hotels()
        funnel_df = self._extract_fact()
        
        logger.info(
            f"Donusum tamamlandi: "
            f"users={len(users_df)}, hotels={len(hotels_df)}, events={len(funnel_df)}"
        )
        
        return users_df, hotels_df, funnel_df

    def _normalize_strings(self) -> None:
        string_cols = ['country', 'hotel_name', 'device_type', 'page_name', 
                       'search_query', 'payment_status', 'currency']
        
        for col in string_cols:
            if col in self.df.columns:
                self.df[col] = (
                    self.df[col]
                    .astype(str)
                    .str.strip()
                    .str.lower()
                    .replace('nan', np.nan)
                )
        
        logger.debug(f"String normalizasyonu tamamlandi: {[c for c in string_cols if c in self.df.columns]}")

    def _cast_types(self) -> None:
        if 'timestamp' in self.df.columns:
            self.df['timestamp'] = pd.to_datetime(self.df['timestamp'], errors='coerce')
            logger.debug("'timestamp' kolonu datetime'a cevirildi")
        
        numeric_cols = ['num_guests', 'hotel_price', 'hotel_rating']
        for col in numeric_cols:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')

    def _extract_users(self) -> pd.DataFrame:
        cols = USER_SCHEMA["columns"]
        
        source_cols = ['user_id', 'subscriber_id', 'has_email_contact_permission', 
                       'has_phone_contact_permission', 'timestamp']
        available_cols = [c for c in source_cols if c in self.df.columns]
        
        temp_df = self.df[available_cols].copy()
        
        temp_df = temp_df.dropna(subset=['user_id'])
        
        if 'timestamp' in temp_df.columns:
            temp_df = temp_df.sort_values('timestamp', ascending=False)
            temp_df = temp_df.drop_duplicates(subset=['user_id'], keep='first')
            temp_df = temp_df.rename(columns={'timestamp': 'updated_at'})
        else:
            temp_df = temp_df.drop_duplicates(subset=['user_id'], keep='first')
            temp_df['updated_at'] = pd.Timestamp.now()
        
        final_cols = [c for c in cols if c in temp_df.columns]
        
        logger.info(f"   ↳ {len(temp_df)} tekil kullanici cikarildi")
        return temp_df[final_cols]

    def _extract_hotels(self) -> pd.DataFrame:
        cols = HOTEL_SCHEMA["columns"]
        
        source_cols = ['hotel_id', 'hotel_name', 'hotel_rating', 'country', 'currency']
        available_cols = [c for c in source_cols if c in self.df.columns]
        
        temp_df = self.df[available_cols].copy()
        
        temp_df = temp_df.dropna(subset=['hotel_id'])
        
        temp_df = temp_df.drop_duplicates(subset=['hotel_id'], keep='first')
        
        final_cols = [c for c in cols if c in temp_df.columns]
        
        logger.info(f"   ↳ {len(temp_df)} tekil otel cikarildi")
        return temp_df[final_cols]

    def _extract_fact(self) -> pd.DataFrame:
        cols = FUNNEL_SCHEMA["columns"]
        
        available_cols = [c for c in cols if c in self.df.columns]
        fact_df = self.df[available_cols].copy()
        
        if 'request_id' in fact_df.columns:
            fact_df = fact_df.dropna(subset=['request_id'])
        
        logger.info(f"   ↳ {len(fact_df)} funnel olayi cikarildi")
        return fact_df
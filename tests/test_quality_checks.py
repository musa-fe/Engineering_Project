import pytest
import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils.quality_checks import DataQuality


class TestDataQuality:
    
    @pytest.fixture
    def valid_df(self):
        return pd.DataFrame({
            'id': [1, 2, 3],
            'name': ['Alice', 'Bob', 'Charlie'],
            'email': ['a@test.com', 'b@test.com', 'c@test.com']
        })
    
    @pytest.fixture
    def df_with_nulls(self):
        return pd.DataFrame({
            'id': [1, None, 3],
            'name': ['Alice', 'Bob', None],
            'email': ['a@test.com', 'b@test.com', 'c@test.com']
        })
    
    @pytest.fixture
    def df_with_duplicates(self):
        return pd.DataFrame({
            'id': [1, 2, 1],
            'name': ['Alice', 'Bob', 'Alice'],
            'email': ['a@test.com', 'b@test.com', 'a@test.com']
        })
    
    def test_check_nulls_passes_with_valid_data(self, valid_df):
        result = DataQuality.check_nulls(valid_df, ['id', 'name'], 'test_table')
        assert result is True
    
    def test_check_nulls_fails_with_null_values(self, df_with_nulls):
        with pytest.raises(ValueError) as exc_info:
            DataQuality.check_nulls(df_with_nulls, ['id'], 'test_table')
        
        assert 'VERI KALITESI HATASI' in str(exc_info.value)
    
    def test_check_nulls_skips_missing_columns(self, valid_df):
        result = DataQuality.check_nulls(valid_df, ['id', 'olmayan_kolon'], 'test_table')
        assert result is True
    
    def test_check_duplicates_passes_with_unique_data(self, valid_df):
        result = DataQuality.check_duplicates(valid_df, ['id'], 'test_table')
        assert result is True
    
    def test_check_duplicates_fails_with_duplicates(self, df_with_duplicates):
        with pytest.raises(ValueError) as exc_info:
            DataQuality.check_duplicates(df_with_duplicates, ['id'], 'test_table')
        
        assert 'VERI KALITESI HATASI' in str(exc_info.value)
    
    def test_validate_schema_passes_with_matching_columns(self, valid_df):
        result = DataQuality.validate_schema(
            valid_df, 
            ['id', 'name', 'email'], 
            'test_table'
        )
        assert result is True
    
    def test_validate_schema_fails_with_missing_columns(self, valid_df):
        with pytest.raises(ValueError) as exc_info:
            DataQuality.validate_schema(
                valid_df, 
                ['id', 'name', 'email', 'phone'],
                'test_table'
            )
        
        assert 'SEMA HATASI' in str(exc_info.value)
    
    def test_validate_schema_strict_fails_with_extra_columns(self, valid_df):
        with pytest.raises(ValueError) as exc_info:
            DataQuality.validate_schema(
                valid_df, 
                ['id', 'name'],
                'test_table',
                strict=True
            )
        
        assert 'SEMA HATASI' in str(exc_info.value)
    
    def test_run_all_checks_passes_with_valid_data(self, valid_df):
        result = DataQuality.run_all_checks(
            valid_df,
            'test_table',
            'id',
            ['id', 'name', 'email']
        )
        assert result is True
    
    def test_run_all_checks_fails_on_first_error(self, df_with_nulls):
        with pytest.raises(ValueError):
            DataQuality.run_all_checks(
                df_with_nulls,
                'test_table',
                'id',
                ['id', 'name', 'email']
            )

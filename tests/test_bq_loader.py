import pytest
import pandas as pd
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestBigQueryLoader:
    
    @pytest.fixture
    def sample_df(self):
        return pd.DataFrame({
            'hotel_id': [1, 2, 3],
            'hotel_name': ['Hotel A', 'Hotel B', 'Hotel C'],
            'rating': [4.5, 3.8, 4.2]
        })
    
    @pytest.fixture
    def schema(self):
        return {
            'table_name': 'test_hotels',
            'columns': ['hotel_id', 'hotel_name', 'rating'],
            'pk': 'hotel_id'
        }
    
    @patch('src.loaders.bq_loader.bigquery.Client')
    def test_loader_initialization(self, mock_client):
        from src.loaders.bq_loader import BigQueryLoader
        
        loader = BigQueryLoader(dataset_id='test_dataset')
        
        assert loader.dataset_id == 'test_dataset'
        mock_client.assert_called_once()
    
    @patch('src.loaders.bq_loader.bigquery.Client')
    def test_load_empty_dataframe_skipped(self, mock_client, schema):
        from src.loaders.bq_loader import BigQueryLoader
        
        loader = BigQueryLoader()
        empty_df = pd.DataFrame()
        
        loader.load(empty_df, 'test_table', schema)
        
        assert not mock_client.return_value.load_table_from_dataframe.called
    
    @patch('src.loaders.bq_loader.bigquery.Client')
    def test_merge_query_structure(self, mock_client, sample_df, schema):
        from src.loaders.bq_loader import BigQueryLoader
        
        mock_client.return_value.project = 'test-project'
        mock_job = MagicMock()
        mock_client.return_value.load_table_from_dataframe.return_value = mock_job
        mock_client.return_value.get_table.return_value = MagicMock()
        
        loader = BigQueryLoader()
        loader.load(sample_df, 'test_hotels', schema)
        
        assert mock_client.return_value.query.called
        
        executed_sql = mock_client.return_value.query.call_args[0][0]
        
        assert 'MERGE' in executed_sql
        assert 'WHEN MATCHED THEN' in executed_sql
        assert 'WHEN NOT MATCHED THEN' in executed_sql
        assert 'hotel_id' in executed_sql
    
    @patch('src.loaders.bq_loader.bigquery.Client')
    def test_exception_is_raised_for_retry(self, mock_client, sample_df, schema):
        from src.loaders.bq_loader import BigQueryLoader
        
        mock_client.return_value.load_table_from_dataframe.side_effect = Exception("BQ Hatasi")
        
        loader = BigQueryLoader()
        
        with pytest.raises(Exception) as exc_info:
            loader.load(sample_df, 'test_hotels', schema)
        
        assert "BQ Hatasi" in str(exc_info.value)

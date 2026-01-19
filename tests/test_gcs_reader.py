import pytest
import pandas as pd
from unittest.mock import patch, MagicMock
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.readers.gcs_reader import GCSReader, LocalReader, BaseReader


class TestGCSReader:
    
    @pytest.fixture
    def sample_df(self):
        return pd.DataFrame({
            'id': [1, 2, 3],
            'value': ['a', 'b', 'c']
        })
    
    def test_gcsreader_is_base_reader_subclass(self):
        assert issubclass(GCSReader, BaseReader)
    
    def test_localreader_is_base_reader_subclass(self):
        assert issubclass(LocalReader, BaseReader)
    
    @patch('src.readers.gcs_reader.pd.read_parquet')
    def test_gcs_path_detection(self, mock_read, sample_df):
        mock_read.return_value = sample_df
        
        reader = GCSReader()
        result = reader.read('gs://my-bucket/data/file.parquet')
        
        mock_read.assert_called_once_with('gs://my-bucket/data/file.parquet')
        assert len(result) == 3
    
    @patch('src.readers.gcs_reader.os.path.exists')
    @patch('src.readers.gcs_reader.pd.read_parquet')
    def test_local_path_detection(self, mock_read, mock_exists, sample_df):
        mock_exists.return_value = True
        mock_read.return_value = sample_df
        
        reader = GCSReader()
        result = reader.read('/local/path/file.parquet')
        
        mock_read.assert_called_once_with('/local/path/file.parquet')
        assert len(result) == 3
    
    @patch('src.readers.gcs_reader.os.path.exists')
    def test_local_file_not_found_raises_error(self, mock_exists):
        mock_exists.return_value = False
        
        reader = GCSReader()
        
        with pytest.raises(FileNotFoundError):
            reader.read('/olmayan/dosya.parquet')
    
    @patch('src.readers.gcs_reader.pd.read_parquet')
    def test_read_daily_partition_constructs_correct_path(self, mock_read, sample_df):
        mock_read.return_value = sample_df
        
        reader = GCSReader()
        reader.read_daily_partition('gs://bucket/logs', '2025-01-15')
        
        expected_path = 'gs://bucket/logs/date=2025-01-15/'
        mock_read.assert_called_once_with(expected_path)


class TestLocalReader:
    
    @pytest.fixture
    def sample_df(self):
        return pd.DataFrame({'col': [1, 2, 3]})
    
    @patch('src.readers.gcs_reader.os.path.exists')
    @patch('src.readers.gcs_reader.pd.read_parquet')
    def test_local_reader_reads_file(self, mock_read, mock_exists, sample_df):
        mock_exists.return_value = True
        mock_read.return_value = sample_df
        
        reader = LocalReader()
        result = reader.read('/path/to/file.parquet')
        
        mock_read.assert_called_once()
        assert len(result) == 3
    
    @patch('src.readers.gcs_reader.os.path.exists')
    def test_local_reader_raises_on_missing_file(self, mock_exists):
        mock_exists.return_value = False
        
        reader = LocalReader()
        
        with pytest.raises(FileNotFoundError):
            reader.read('/eksik/dosya.parquet')

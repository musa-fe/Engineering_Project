import pytest
import pandas as pd
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestMySQLLoader:
    
    @pytest.fixture
    def sample_df(self):
        return pd.DataFrame({
            'user_id': [1, 2, 3],
            'name': ['Alice', 'Bob', 'Charlie'],
            'email': ['a@test.com', 'b@test.com', 'c@test.com']
        })
    
    @pytest.fixture
    def schema(self):
        return {
            'table_name': 'test_users',
            'columns': ['user_id', 'name', 'email'],
            'pk': 'user_id'
        }
    
    @patch('src.loaders.mysql_loader.create_engine')
    def test_loader_initialization(self, mock_engine):
        from src.loaders.mysql_loader import MySQLLoader
        
        loader = MySQLLoader(
            host='testhost',
            port='3306',
            user='testuser',
            password='testpass',
            database='testdb'
        )
        
        mock_engine.assert_called_once()
        call_args = mock_engine.call_args[0][0]
        assert 'testhost' in call_args
        assert '3306' in call_args
        assert 'testuser' in call_args
        assert 'testdb' in call_args
    
    @patch('src.loaders.mysql_loader.create_engine')
    def test_load_empty_dataframe_skipped(self, mock_engine, schema):
        from src.loaders.mysql_loader import MySQLLoader
        
        loader = MySQLLoader()
        empty_df = pd.DataFrame()
        
        loader.load(empty_df, 'test_table', schema)
        
        assert not mock_engine.return_value.begin.called
    
    @patch('src.loaders.mysql_loader.inspect')
    @patch('src.loaders.mysql_loader.create_engine')
    def test_upsert_sql_structure(self, mock_engine, mock_inspect, sample_df, schema):
        from src.loaders.mysql_loader import MySQLLoader
        
        mock_inspect.return_value.has_table.return_value = True
        
        mock_conn = MagicMock()
        mock_engine.return_value.begin.return_value.__enter__ = MagicMock(return_value=mock_conn)
        mock_engine.return_value.begin.return_value.__exit__ = MagicMock(return_value=False)
        
        loader = MySQLLoader()
        loader.load(sample_df, 'test_users', schema)
        
        assert mock_conn.execute.called
        
        executed_sql = str(mock_conn.execute.call_args[0][0])
        
        assert 'INSERT INTO' in executed_sql
        assert 'ON DUPLICATE KEY UPDATE' in executed_sql
        assert 'user_id' in executed_sql
    
    @patch('src.loaders.mysql_loader.create_engine')
    def test_chunk_size_configurable(self, mock_engine):
        from src.loaders.mysql_loader import MySQLLoader
        
        loader = MySQLLoader(chunk_size=5000)
        assert loader.chunk_size == 5000
        
        loader2 = MySQLLoader(chunk_size=100)
        assert loader2.chunk_size == 100

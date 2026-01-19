import pytest
import pandas as pd
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.transformers.funnel_transformer import FunnelTransformer


@pytest.fixture
def sample_data():
    data = {
        'request_id': ['req1', 'req2', 'req3'],
        'user_id': [101, 102, 101], 
        'hotel_id': [50, 50, 60],
        'timestamp': ['2025-01-01 10:00:00', '2025-01-01 11:00:00', '2025-01-01 12:00:00'],
        'page_name': ['search', 'booking', 'search'],
        'subscriber_id': [1, 2, 1],
        'has_email_contact_permission': ['yes', 'no', 'yes'],
        'has_phone_contact_permission': [None, None, None],
        'hotel_name': ['Hotel A', 'Hotel A', 'Hotel B'],
        'hotel_rating': [4.5, 4.5, 3.0],
        'country': ['TR', 'TR', 'DE'],
        'currency': ['TRY', 'TRY', 'EUR'],
        'funnel_id': ['f1', 'f2', 'f3'],
        'session_id': ['s1', 's2', 's3'],
        'device_type': ['mobile', 'web', 'mobile'],
        'search_query': ['antalya', None, 'berlin'],
        'num_guests': [2, 1, 2],
        'payment_status': [None, 'success', None],
        'confirmation_number': [None, 'CN123', None],
        'hotel_price': [100.0, 100.0, 50.0]
    }
    return pd.DataFrame(data)


def test_transformer_outputs(sample_data):
    transformer = FunnelTransformer(sample_data)
    users, hotels, fact = transformer.transform()
    
    assert not users.empty
    assert not hotels.empty
    assert not fact.empty
    
    assert len(users) == 2
    assert users.loc[users['user_id'] == 101].shape[0] == 1
    
    assert len(hotels) == 2
    
    assert 'updated_at' in users.columns
    assert 'hotel_name' in hotels.columns
    assert 'payment_status' in fact.columns


def test_null_handling(sample_data):
    sample_data.loc[0, 'request_id'] = None
    
    transformer = FunnelTransformer(sample_data)
    _, _, fact = transformer.transform()
    
    assert len(fact) == 2
from google.cloud import bigquery

USER_SCHEMA = {
    "table_name": "dim_users",
    "columns": [
        "user_id",          
        "subscriber_id",
        "has_email_contact_permission",
        "has_phone_contact_permission",
        "updated_at"       
    ],
    "pk": "user_id",
    "bq_schema": [
        bigquery.SchemaField("user_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("subscriber_id", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("has_email_contact_permission", "BOOLEAN", mode="NULLABLE"),
        bigquery.SchemaField("has_phone_contact_permission", "BOOLEAN", mode="NULLABLE"),
        bigquery.SchemaField("updated_at", "TIMESTAMP", mode="NULLABLE"),
    ]
}

HOTEL_SCHEMA = {
    "table_name": "dim_hotels",
    "columns": [
        "hotel_id",        
        "hotel_name",
        "hotel_rating",
        "country",
        "currency"
    ],
    "pk": "hotel_id",
    "bq_schema": [
        bigquery.SchemaField("hotel_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("hotel_name", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("hotel_rating", "FLOAT", mode="NULLABLE"),
        bigquery.SchemaField("country", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("currency", "STRING", mode="NULLABLE"),
    ]
}

FUNNEL_SCHEMA = {
    "table_name": "fact_funnel",
    "columns": [
        "request_id",       
        "funnel_id",       
        "session_id",
        "user_id",          
        "hotel_id",         
        "timestamp",
        "page_name",        
        "device_type",
        "search_query",     
        "num_guests",
        "payment_status",   
        "confirmation_number",
        "hotel_price"
    ],
    "pk": "request_id",
    "bq_schema": [
        bigquery.SchemaField("request_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("funnel_id", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("session_id", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("user_id", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("hotel_id", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("timestamp", "TIMESTAMP", mode="NULLABLE"),
        bigquery.SchemaField("page_name", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("device_type", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("search_query", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("num_guests", "INTEGER", mode="NULLABLE"),
        bigquery.SchemaField("payment_status", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("confirmation_number", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("hotel_price", "FLOAT", mode="NULLABLE"),
    ]
}
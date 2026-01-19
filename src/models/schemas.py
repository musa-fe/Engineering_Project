    
USER_SCHEMA = {
    "table_name": "dim_users",
    "columns": [
        "user_id",          
        "subscriber_id",
        "has_email_contact_permission",
        "has_phone_contact_permission",
        "updated_at"       
    ],
    "pk": "user_id"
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
    "pk": "hotel_id"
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
    "pk": "request_id"
}
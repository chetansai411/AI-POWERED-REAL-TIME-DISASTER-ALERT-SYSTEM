import sqlite3

# Connect to the database (it will be created if it doesn't exist)
connection = sqlite3.connect('database/database.db')
cursor = connection.cursor()

print("Database connected. Creating tables...")

# Table 1: To store disaster alerts
create_alerts_table_query = """
CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id TEXT UNIQUE,
    source TEXT NOT NULL,
    location TEXT NOT NULL,
    severity TEXT NOT NULL, -- e.g., Moderate, Strong, Severe (from our AI model)
    message TEXT NOT NULL,
    status TEXT NOT NULL, -- Pending, Approved, Sent
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""
cursor.execute(create_alerts_table_query)
print("'alerts' table created successfully.")

# Table 2: To store the contact info of authorities
create_authorities_table_query = """
CREATE TABLE IF NOT EXISTS authorities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    contact_type TEXT NOT NULL, -- 'Email' or 'SMS'
    contact_info TEXT NOT NULL, -- The email address or phone number
    region TEXT NOT NULL -- e.g., 'Mumbai', 'Telangana', 'All'
);
"""
cursor.execute(create_authorities_table_query)
print("'authorities' table created successfully.")

# Table 3: To store all system settings and API keys securely
create_settings_table_query = """
CREATE TABLE IF NOT EXISTS system_settings (
    setting_name TEXT PRIMARY KEY,
    setting_value TEXT NOT NULL
);
"""
cursor.execute(create_settings_table_query)
print("'system_settings' table created successfully.")

# Commit the changes and close the connection
connection.commit()
connection.close()

print("\nDatabase and all tables created successfully. You are ready to go!")
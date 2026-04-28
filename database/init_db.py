"""
Database initialization module
Creates database and tables from schema.sql
"""

import sqlite3
import os
from werkzeug.security import generate_password_hash

def init_database(db_path='taxi_booking.db'):
    """Initialize database with schema and sample data"""
    
    # Remove existing database for fresh start (optional)
    # if os.path.exists(db_path):
    #     os.remove(db_path)
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Read and execute schema
    schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
    with open(schema_path, 'r') as f:
        schema = f.read()
        cursor.executescript(schema)
    
    # Insert sample users (for testing)
    sample_users = [
        ('John Rider', 'rider@example.com', generate_password_hash('rider123'), '1234567890', 'rider'),
        ('Mike Driver', 'driver@example.com', generate_password_hash('driver123'), '0987654321', 'driver'),
        ('Sarah Rider', 'sarah@example.com', generate_password_hash('sarah123'), '1112223333', 'rider'),
        ('Tom Driver', 'tom@example.com', generate_password_hash('tom123'), '4445556666', 'driver'),
    ]
    
    try:
        cursor.executemany(
            'INSERT INTO users (name, email, password, phone, role) VALUES (?, ?, ?, ?, ?)',
            sample_users
        )
        
        # Insert sample driver locations
        sample_locations = [
            (2, 18.5204, 73.8567, 'online'),  # Pune coordinates
            (4, 18.5314, 73.8446, 'online'),
        ]
        
        cursor.executemany(
            'INSERT INTO driver_locations (driver_id, latitude, longitude, availability) VALUES (?, ?, ?, ?)',
            sample_locations
        )
        
        conn.commit()
        print("✅ Database initialized successfully!")
        print("\n📋 Sample Login Credentials:")
        print("Rider: rider@example.com / rider123")
        print("Driver: driver@example.com / driver123")
        
    except sqlite3.IntegrityError:
        print("⚠️  Sample data already exists, skipping...")
    
    conn.close()

if __name__ == '__main__':
    init_database()
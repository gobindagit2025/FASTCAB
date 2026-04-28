"""
Driver Location model for tracking driver availability and position
"""

import sqlite3
from config import Config

class DriverLocation:
    """Driver location model"""
    
    def __init__(self, db_path=None):
        self.db_path = db_path or Config.DATABASE_PATH
    
    def _get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def update_location(self, driver_id, latitude, longitude):
        """Update driver location"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE driver_locations 
                SET latitude = ?, longitude = ?, updated_at = CURRENT_TIMESTAMP
                WHERE driver_id = ?
            ''', (latitude, longitude, driver_id))
            
            conn.commit()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
        finally:
            conn.close()
    
    def update_availability(self, driver_id, availability):
        """Update driver availability status"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE driver_locations 
                SET availability = ?, updated_at = CURRENT_TIMESTAMP
                WHERE driver_id = ?
            ''', (availability, driver_id))
            
            conn.commit()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
        finally:
            conn.close()
    
    def get_driver_location(self, driver_id):
        """Get driver location"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM driver_locations WHERE driver_id = ?
        ''', (driver_id,))
        
        location = cursor.fetchone()
        conn.close()
        
        if location:
            return dict(location)
        return None
    
    def get_available_drivers(self):
        """Get all available drivers"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT dl.driver_id, dl.latitude, dl.longitude, 
                   dl.availability, u.name, u.phone
            FROM driver_locations dl
            JOIN users u ON dl.driver_id = u.id
            WHERE dl.availability = 'online'
        ''')
        
        drivers = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return drivers
    
    def get_nearby_drivers(self, latitude, longitude, radius_km=10):
        """
        Get drivers within a certain radius
        Simple calculation - for production use proper geospatial queries
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Rough approximation: 1 degree ≈ 111 km
        lat_delta = radius_km / 111.0
        lng_delta = radius_km / (111.0 * abs(latitude))
        
        cursor.execute('''
            SELECT dl.driver_id, dl.latitude, dl.longitude, 
                   dl.availability, u.name, u.phone,
                   ABS(dl.latitude - ?) as lat_diff,
                   ABS(dl.longitude - ?) as lng_diff
            FROM driver_locations dl
            JOIN users u ON dl.driver_id = u.id
            WHERE dl.availability = 'online'
                AND ABS(dl.latitude - ?) <= ?
                AND ABS(dl.longitude - ?) <= ?
        ''', (latitude, longitude, latitude, lat_delta, longitude, lng_delta))
        
        drivers = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return drivers
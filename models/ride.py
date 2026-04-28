"""
Ride model for handling ride bookings
"""

import sqlite3
from config import Config

class Ride:
    """Ride model for managing taxi bookings"""
    
    def __init__(self, db_path=None):
        self.db_path = db_path or Config.DATABASE_PATH
    
    def _get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def create_ride(self, rider_id, start_location, start_lat, start_lng,
                    end_location, end_lat, end_lng, vehicle_type, payment_type,
                    distance=None, fare=None):
        """Create a new ride request"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO rides (rider_id, start_location, start_lat, start_lng,
                                 end_location, end_lat, end_lng, vehicle_type,
                                 payment_type, distance, fare, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending')
            ''', (rider_id, start_location, start_lat, start_lng,
                  end_location, end_lat, end_lng, vehicle_type,
                  payment_type, distance, fare))
            
            conn.commit()
            ride_id = cursor.lastrowid
            return {'success': True, 'ride_id': ride_id}
        except Exception as e:
            return {'success': False, 'error': str(e)}
        finally:
            conn.close()
    
    def get_ride_by_id(self, ride_id):
        """Get ride details by ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM ride_history_view WHERE ride_id = ?', (ride_id,))
        ride = cursor.fetchone()
        conn.close()
        
        if ride:
            return dict(ride)
        return None
    
    def get_pending_rides_for_drivers(self):
        """Get all pending rides for driver notification"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM ride_history_view 
            WHERE status = 'pending' AND driver_id IS NULL
            ORDER BY created_at DESC
        ''')
        
        rides = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return rides
    
    def assign_driver(self, ride_id, driver_id):
        """Assign driver to a ride"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE rides 
                SET driver_id = ?, status = 'confirmed', updated_at = CURRENT_TIMESTAMP
                WHERE ride_id = ? AND status = 'pending'
            ''', (driver_id, ride_id))
            
            conn.commit()
            
            if cursor.rowcount > 0:
                return {'success': True}
            return {'success': False, 'error': 'Ride not available'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
        finally:
            conn.close()
    
    def update_ride_status(self, ride_id, status):
        """Update ride status"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE rides 
                SET status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE ride_id = ?
            ''', (status, ride_id))
            
            conn.commit()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
        finally:
            conn.close()
    
    def get_rider_rides(self, rider_id, limit=20):
        """Get all rides for a rider"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM ride_history_view 
            WHERE rider_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        ''', (rider_id, limit))
        
        rides = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return rides
    
    def get_driver_rides(self, driver_id, status=None, limit=20):
        """Get all rides for a driver"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if status:
            cursor.execute('''
                SELECT * FROM ride_history_view 
                WHERE driver_id = ? AND status = ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (driver_id, status, limit))
        else:
            cursor.execute('''
                SELECT * FROM ride_history_view 
                WHERE driver_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (driver_id, limit))
        
        rides = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return rides
    
    def get_active_ride_for_rider(self, rider_id):
        """Get active ride for rider"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM ride_history_view 
            WHERE rider_id = ? AND status IN ('pending', 'confirmed')
            ORDER BY created_at DESC
            LIMIT 1
        ''', (rider_id,))
        
        ride = cursor.fetchone()
        conn.close()
        
        if ride:
            return dict(ride)
        return None
    
    def get_active_ride_for_driver(self, driver_id):
        """Get active ride for driver"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM ride_history_view 
            WHERE driver_id = ? AND status = 'confirmed'
            ORDER BY created_at DESC
            LIMIT 1
        ''', (driver_id,))
        
        ride = cursor.fetchone()
        conn.close()
        
        if ride:
            return dict(ride)
        return None
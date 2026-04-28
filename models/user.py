"""
User model for handling user data
"""

import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config

class User:
    """User model for riders and drivers"""
    
    def __init__(self, db_path=None):
        self.db_path = db_path or Config.DATABASE_PATH
    
    def _get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def create_user(self, name, email, password, phone, role):
        """Create a new user"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            hashed_password = generate_password_hash(password)
            cursor.execute(
                '''INSERT INTO users (name, email, password, phone, role)
                   VALUES (?, ?, ?, ?, ?)''',
                (name, email, hashed_password, phone, role)
            )
            conn.commit()
            user_id = cursor.lastrowid
            
            # If driver, create location entry
            if role == 'driver':
                cursor.execute(
                    '''INSERT INTO driver_locations (driver_id, latitude, longitude, availability)
                       VALUES (?, 0, 0, 'offline')''',
                    (user_id,)
                )
                conn.commit()
            
            return {'success': True, 'user_id': user_id}
        except sqlite3.IntegrityError:
            return {'success': False, 'error': 'Email already exists'}
        finally:
            conn.close()
    
    def verify_user(self, email, password):
        """Verify user credentials"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            return {
                'success': True,
                'user': {
                    'id': user['id'],
                    'name': user['name'],
                    'email': user['email'],
                    'phone': user['phone'],
                    'role': user['role']
                }
            }
        return {'success': False, 'error': 'Invalid credentials'}
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, name, email, phone, role FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return dict(user)
        return None
    
    def get_user_by_email(self, email):
        """Get user by email"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, name, email, phone, role FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return dict(user)
        return None
    
    def update_password(self, email, new_password):
        """Update user password"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            hashed_password = generate_password_hash(new_password)
            cursor.execute(
                'UPDATE users SET password = ?, updated_at = CURRENT_TIMESTAMP WHERE email = ?',
                (hashed_password, email)
            )
            conn.commit()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
        finally:
            conn.close()
    
    def get_all_drivers(self):
        """Get all drivers with their location info"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT u.id, u.name, u.email, u.phone,
                   dl.latitude, dl.longitude, dl.availability
            FROM users u
            JOIN driver_locations dl ON u.id = dl.driver_id
            WHERE u.role = 'driver'
        ''')
        
        drivers = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return drivers
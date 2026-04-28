"""
Driver routes for accepting and managing rides
"""

from flask import Blueprint, render_template, request, jsonify, session, flash, redirect, url_for
from models.ride import Ride
from models.driver_location import DriverLocation
from utils.auth_helper import login_required, role_required
from config import Config

driver_bp = Blueprint('driver', __name__)
ride_model = Ride()
driver_location_model = DriverLocation()

@driver_bp.route('/dashboard')
@role_required('driver')
def dashboard():
    """Driver dashboard"""
    # Get driver's current location and availability
    location = driver_location_model.get_driver_location(session['user_id'])
    
    # Get active ride (only confirmed rides)
    active_ride = ride_model.get_active_ride_for_driver(session['user_id'])
    
    # If ride is completed or cancelled, don't show as active
    if active_ride and active_ride['status'] in ['completed', 'cancelled']:
        active_ride = None
        # Update driver availability back to online
        driver_location_model.update_availability(session['user_id'], 'online')
    
    # Get pending rides
    pending_rides = ride_model.get_pending_rides_for_drivers()
    
    return render_template('driver/dashboard.html',
                         location=location,
                         active_ride=active_ride,
                         pending_rides=pending_rides,
                         google_maps_api_key=Config.GOOGLE_MAPS_API_KEY)

@driver_bp.route('/update-location', methods=['POST'])
@role_required('driver')
def update_location():
    """Update driver's current location"""
    data = request.json
    latitude = float(data.get('latitude'))
    longitude = float(data.get('longitude'))
    
    result = driver_location_model.update_location(session['user_id'], latitude, longitude)
    
    if result['success']:
        return jsonify({'success': True, 'message': 'Location updated'})
    
    return jsonify({'success': False, 'error': 'Failed to update location'}), 400

@driver_bp.route('/toggle-availability', methods=['POST'])
@role_required('driver')
def toggle_availability():
    """Toggle driver online/offline status"""
    data = request.json
    availability = data.get('availability', 'offline')
    
    if availability not in ['online', 'offline', 'busy']:
        return jsonify({'success': False, 'error': 'Invalid availability status'}), 400
    
    result = driver_location_model.update_availability(session['user_id'], availability)
    
    if result['success']:
        return jsonify({
            'success': True,
            'availability': availability,
            'message': f'Status changed to {availability}'
        })
    
    return jsonify({'success': False, 'error': 'Failed to update status'}), 400

@driver_bp.route('/get-ride-requests')
@role_required('driver')
def get_ride_requests():
    """Get pending ride requests"""
    rides = ride_model.get_pending_rides_for_drivers()
    
    return jsonify({
        'success': True,
        'rides': rides,
        'count': len(rides)
    })

@driver_bp.route('/accept-ride/<int:ride_id>', methods=['POST'])
@role_required('driver')
def accept_ride(ride_id):
    """Accept a ride request"""
    # Check if driver has active ride
    active_ride = ride_model.get_active_ride_for_driver(session['user_id'])
    
    if active_ride:
        return jsonify({
            'success': False,
            'error': 'You already have an active ride'
        }), 400
    
    # Assign driver to ride
    result = ride_model.assign_driver(ride_id, session['user_id'])
    
    if result['success']:
        # Update driver availability to busy
        driver_location_model.update_availability(session['user_id'], 'busy')
        
        return jsonify({
            'success': True,
            'message': 'Ride accepted!',
            'ride_id': ride_id
        })
    
    return jsonify({
        'success': False,
        'error': result.get('error', 'Failed to accept ride')
    }), 400

@driver_bp.route('/complete-ride/<int:ride_id>', methods=['POST'])
@role_required('driver')
def complete_ride(ride_id):
    """Mark ride as completed"""
    ride = ride_model.get_ride_by_id(ride_id)
    
    if not ride or ride['driver_id'] != session['user_id']:
        return jsonify({'success': False, 'error': 'Ride not found'}), 404
    
    if ride['status'] != 'confirmed':
        return jsonify({'success': False, 'error': 'Cannot complete this ride'}), 400
    
    result = ride_model.update_ride_status(ride_id, 'completed')
    
    if result['success']:
        # Update driver availability back to online
        driver_location_model.update_availability(session['user_id'], 'online')
        
        return jsonify({
            'success': True,
            'message': 'Ride completed successfully!'
        })
    
    return jsonify({'success': False, 'error': 'Failed to complete ride'}), 400

@driver_bp.route('/cancel-ride/<int:ride_id>', methods=['POST'])
@role_required('driver')
def cancel_ride(ride_id):
    """Cancel a ride"""
    ride = ride_model.get_ride_by_id(ride_id)
    
    if not ride or ride['driver_id'] != session['user_id']:
        return jsonify({'success': False, 'error': 'Ride not found'}), 404
    
    if ride['status'] != 'confirmed':
        return jsonify({'success': False, 'error': 'Cannot cancel this ride'}), 400
    
    result = ride_model.update_ride_status(ride_id, 'cancelled')
    
    if result['success']:
        # Update driver availability back to online
        driver_location_model.update_availability(session['user_id'], 'online')
        
        return jsonify({
            'success': True,
            'message': 'Ride cancelled'
        })
    
    return jsonify({'success': False, 'error': 'Failed to cancel ride'}), 400

@driver_bp.route('/ride-history')
@role_required('driver')
def ride_history():
    """View ride history"""
    rides = ride_model.get_driver_rides(session['user_id'])
    return render_template('driver/ride_history.html', rides=rides)

@driver_bp.route('/get-daily-stats')
@role_required('driver')
def get_daily_stats():
    """Get today's earnings and ride statistics - Updates every 24 hours"""
    import sqlite3
    from datetime import datetime
    from config import Config
    
    # Connect to database
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    try:
        # Get current date and time
        now = datetime.now()
        today_date = now.strftime('%Y-%m-%d')  # Format: 2024-11-12
        
        # Get today's completed rides ONLY (resets at midnight)
        cursor.execute('''
            SELECT 
                COUNT(*) as ride_count, 
                COALESCE(SUM(fare), 0) as total_earnings,
                COALESCE(SUM(distance), 0) as total_distance
            FROM rides
            WHERE driver_id = ? 
            AND status = 'completed'
            AND DATE(created_at) = ?
        ''', (session['user_id'], today_date))
        
        today_stats = cursor.fetchone()
        
        # Get yesterday's stats for comparison
        yesterday = (now.replace(hour=0, minute=0, second=0, microsecond=0) - 
                    __import__('datetime').timedelta(days=1)).strftime('%Y-%m-%d')
        
        cursor.execute('''
            SELECT 
                COUNT(*) as ride_count, 
                COALESCE(SUM(fare), 0) as total_earnings
            FROM rides
            WHERE driver_id = ? 
            AND status = 'completed'
            AND DATE(created_at) = ?
        ''', (session['user_id'], yesterday))
        
        yesterday_stats = cursor.fetchone()
        
        # Calculate percentage change
        today_earnings = float(today_stats['total_earnings'])
        yesterday_earnings = float(yesterday_stats['total_earnings'])
        
        if yesterday_earnings > 0:
            earnings_change = ((today_earnings - yesterday_earnings) / yesterday_earnings) * 100
        else:
            earnings_change = 100 if today_earnings > 0 else 0
        
        # Get this week's total
        week_start = (now - __import__('datetime').timedelta(days=now.weekday())).strftime('%Y-%m-%d')
        
        cursor.execute('''
            SELECT 
                COUNT(*) as ride_count, 
                COALESCE(SUM(fare), 0) as total_earnings
            FROM rides
            WHERE driver_id = ? 
            AND status = 'completed'
            AND DATE(created_at) >= ?
        ''', (session['user_id'], week_start))
        
        week_stats = cursor.fetchone()
        
        # Calculate online time for today
        cursor.execute('''
            SELECT 
                availability,
                updated_at
            FROM driver_locations
            WHERE driver_id = ?
        ''', (session['user_id'],))
        
        location = cursor.fetchone()
        
        # Simple online time calculation
        online_time = "0h"
        if location and location['availability'] == 'online':
            try:
                last_update = datetime.strptime(location['updated_at'], '%Y-%m-%d %H:%M:%S')
                if last_update.date() == now.date():
                    hours_online = (now - last_update).total_seconds() / 3600
                    online_time = f"{int(hours_online)}h {int((hours_online % 1) * 60)}m"
                else:
                    online_time = "< 1h"
            except:
                online_time = "Active"
        
        conn.close()
        
        return jsonify({
            'success': True,
            'today': {
                'rides': today_stats['ride_count'],
                'earnings': float(today_stats['total_earnings']),
                'distance': float(today_stats['total_distance']),
                'date': today_date
            },
            'yesterday': {
                'rides': yesterday_stats['ride_count'],
                'earnings': float(yesterday_stats['total_earnings'])
            },
            'week': {
                'rides': week_stats['ride_count'],
                'earnings': float(week_stats['total_earnings'])
            },
            'earnings_change': round(earnings_change, 1),
            'online_time': online_time,
            'last_updated': now.strftime('%H:%M:%S')
        })
        
    except Exception as e:
        conn.close()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
"""
Rider routes for booking and managing rides
"""

from flask import Blueprint, render_template, request, jsonify, session, flash, redirect, url_for
from models.ride import Ride
from models.driver_location import DriverLocation
from utils.auth_helper import login_required, role_required
from utils.distance_calculator import calculate_distance, calculate_fare, estimate_time
from config import Config

rider_bp = Blueprint('rider', __name__)
ride_model = Ride()
driver_location_model = DriverLocation()

@rider_bp.route('/dashboard')
@role_required('rider')
def dashboard():
    """Rider dashboard"""
    # Check for active ride (only pending or confirmed)
    active_ride = ride_model.get_active_ride_for_rider(session['user_id'])
    
    # If ride is completed or cancelled, don't show it as active
    if active_ride and active_ride['status'] in ['completed', 'cancelled']:
        active_ride = None
    
    return render_template('rider/dashboard.html', 
                         active_ride=active_ride,
                         google_maps_api_key=Config.GOOGLE_MAPS_API_KEY)

@rider_bp.route('/book-ride')
@role_required('rider')
def book_ride():
    """Ride booking page"""
    return render_template('rider/book_ride.html',
                         google_maps_api_key=Config.GOOGLE_MAPS_API_KEY)

@rider_bp.route('/calculate-fare', methods=['POST'])
@role_required('rider')
def calculate_fare_route():
    """Calculate fare for ride"""
    data = request.json
    
    start_lat = float(data.get('start_lat'))
    start_lng = float(data.get('start_lng'))
    end_lat = float(data.get('end_lat'))
    end_lng = float(data.get('end_lng'))
    vehicle_type = data.get('vehicle_type')
    
    # Check if distance is already provided (from OSRM)
    if 'distance' in data and data['distance']:
        distance = float(data['distance'])
    else:
        # Calculate distance using Haversine as fallback
        distance = calculate_distance(start_lat, start_lng, end_lat, end_lng)
    
    # Calculate fare
    fare = calculate_fare(distance, vehicle_type)
    
    # Estimate time
    time = estimate_time(distance)
    
    return jsonify({
        'success': True,
        'distance': distance,
        'fare': fare,
        'estimated_time': time
    })

@rider_bp.route('/confirm-ride', methods=['POST'])
@role_required('rider')
def confirm_ride():
    """Confirm and create ride request"""
    data = request.json
    
    # Extract data
    start_location = data.get('start_location')
    start_lat = float(data.get('start_lat'))
    start_lng = float(data.get('start_lng'))
    end_location = data.get('end_location')
    end_lat = float(data.get('end_lat'))
    end_lng = float(data.get('end_lng'))
    vehicle_type = data.get('vehicle_type')
    payment_type = data.get('payment_type')
    distance = float(data.get('distance'))
    fare = float(data.get('fare'))
    
    # Create ride
    result = ride_model.create_ride(
        rider_id=session['user_id'],
        start_location=start_location,
        start_lat=start_lat,
        start_lng=start_lng,
        end_location=end_location,
        end_lat=end_lat,
        end_lng=end_lng,
        vehicle_type=vehicle_type,
        payment_type=payment_type,
        distance=distance,
        fare=fare
    )
    
    if result['success']:
        return jsonify({
            'success': True,
            'ride_id': result['ride_id'],
            'message': 'Ride request created! Waiting for driver...'
        })
    
    return jsonify({
        'success': False,
        'error': result.get('error', 'Failed to create ride')
    }), 400

@rider_bp.route('/check-ride-status/<int:ride_id>')
@role_required('rider')
def check_ride_status(ride_id):
    """Check current ride status"""
    ride = ride_model.get_ride_by_id(ride_id)
    
    if ride and ride['rider_id'] == session['user_id']:
        return jsonify({
            'success': True,
            'status': ride['status'],
            'driver_name': ride.get('driver_name'),
            'ride': ride
        })
    
    return jsonify({'success': False, 'error': 'Ride not found'}), 404

@rider_bp.route('/cancel-ride/<int:ride_id>', methods=['POST'])
@role_required('rider')
def cancel_ride(ride_id):
    """Cancel a ride"""
    ride = ride_model.get_ride_by_id(ride_id)
    
    if not ride or ride['rider_id'] != session['user_id']:
        return jsonify({'success': False, 'error': 'Ride not found'}), 404
    
    if ride['status'] not in ['pending', 'confirmed']:
        return jsonify({'success': False, 'error': 'Cannot cancel this ride'}), 400
    
    result = ride_model.update_ride_status(ride_id, 'cancelled')
    
    if result['success']:
        return jsonify({'success': True, 'message': 'Ride cancelled'})
    
    return jsonify({'success': False, 'error': 'Failed to cancel ride'}), 400

@rider_bp.route('/ride-history')
@role_required('rider')
def ride_history():
    """View ride history"""
    rides = ride_model.get_rider_rides(session['user_id'])
    return render_template('rider/ride_history.html', rides=rides)

@rider_bp.route('/get-nearby-drivers', methods=['POST'])
@role_required('rider')
def get_nearby_drivers():
    """Get nearby available drivers"""
    data = request.json
    latitude = float(data.get('latitude'))
    longitude = float(data.get('longitude'))
    
    drivers = driver_location_model.get_nearby_drivers(latitude, longitude)
    
    return jsonify({
        'success': True,
        'drivers': drivers,
        'count': len(drivers)
    })
"""
Distance and fare calculation utilities
"""

import math
from config import Config

def calculate_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two coordinates using Haversine formula
    Returns distance in kilometers
    """
    # Radius of Earth in kilometers
    R = 6371.0
    
    # Convert degrees to radians
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    # Differences
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    # Haversine formula
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = R * c
    return round(distance, 2)

def calculate_fare(distance, vehicle_type):
    """
    Calculate fare based on distance and vehicle type
    Returns fare amount
    """
    if vehicle_type not in Config.FARE_RATES:
        return None
    
    base_fare = Config.BASE_FARE[vehicle_type]
    rate_per_km = Config.FARE_RATES[vehicle_type]
    
    # Calculate total fare
    fare = base_fare + (distance * rate_per_km)
    
    return round(fare, 2)

def estimate_time(distance):
    """
    Estimate travel time in minutes
    Assumes average speed of 30 km/h in city
    """
    avg_speed = 30  # km/h
    time_hours = distance / avg_speed
    time_minutes = time_hours * 60
    
    return round(time_minutes, 0)
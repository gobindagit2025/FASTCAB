-- Taxi Booking Application Database Schema

-- Users Table (Both Riders and Drivers)
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    phone TEXT,
    role TEXT NOT NULL CHECK(role IN ('rider', 'driver')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Rides Table
CREATE TABLE IF NOT EXISTS rides (
    ride_id INTEGER PRIMARY KEY AUTOINCREMENT,
    rider_id INTEGER NOT NULL,
    driver_id INTEGER,
    start_location TEXT NOT NULL,
    start_lat REAL NOT NULL,
    start_lng REAL NOT NULL,
    end_location TEXT NOT NULL,
    end_lat REAL NOT NULL,
    end_lng REAL NOT NULL,
    vehicle_type TEXT NOT NULL CHECK(vehicle_type IN ('bike', 'mini', 'sedan', 'suv')),
    payment_type TEXT NOT NULL CHECK(payment_type IN ('cash', 'card', 'online')),
    fare REAL,
    distance REAL,
    status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'confirmed', 'cancelled', 'completed')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (rider_id) REFERENCES users(id),
    FOREIGN KEY (driver_id) REFERENCES users(id)
);

-- Driver Locations Table
CREATE TABLE IF NOT EXISTS driver_locations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    driver_id INTEGER UNIQUE NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    availability TEXT NOT NULL DEFAULT 'offline' CHECK(availability IN ('online', 'offline', 'busy')),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (driver_id) REFERENCES users(id)
);

-- Ride History View
CREATE VIEW IF NOT EXISTS ride_history_view AS
SELECT 
    r.ride_id,
    r.rider_id,
    rider.name as rider_name,
    r.driver_id,
    driver.name as driver_name,
    r.start_location,
    r.end_location,
    r.vehicle_type,
    r.payment_type,
    r.fare,
    r.distance,
    r.status,
    r.created_at,
    r.updated_at
FROM rides r
LEFT JOIN users rider ON r.rider_id = rider.id
LEFT JOIN users driver ON r.driver_id = driver.id;

-- Indexes for better performance
CREATE INDEX IF NOT EXISTS idx_rides_rider ON rides(rider_id);
CREATE INDEX IF NOT EXISTS idx_rides_driver ON rides(driver_id);
CREATE INDEX IF NOT EXISTS idx_rides_status ON rides(status);
CREATE INDEX IF NOT EXISTS idx_driver_locations_availability ON driver_locations(availability);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
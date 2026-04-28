// Driver Dashboard JavaScript

let currentLocation = { lat: 18.5204, lng: 73.8567 }; // Default Pune coordinates
let locationWatchId = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('Driver dashboard loaded');
    
    // Setup availability toggle
    const availabilityToggle = document.getElementById('availabilityToggle');
    if (availabilityToggle) {
        availabilityToggle.addEventListener('change', handleAvailabilityToggle);
        console.log('Availability toggle initialized');
    }
    
    // Check if complete button exists
    const completeBtn = document.getElementById('completeBtn');
    const cancelBtn = document.getElementById('cancelBtn');
    
    if (completeBtn) {
        console.log('Complete button found');
        completeBtn.style.pointerEvents = 'auto';
        completeBtn.style.cursor = 'pointer';
    }
    
    if (cancelBtn) {
        console.log('Cancel button found');
        cancelBtn.style.pointerEvents = 'auto';
        cancelBtn.style.cursor = 'pointer';
    }
    
    // Start tracking driver location
    startLocationTracking();
    
    // Auto-refresh ride requests every 10 seconds
    setInterval(refreshRequests, 10000);
    
    // Load and update daily stats
    updateDailyStats();
    
    // Refresh stats every 30 seconds
    setInterval(updateDailyStats, 30000);
    
    console.log('All driver dashboard features initialized');
});

// Handle availability toggle
async function handleAvailabilityToggle(e) {
    const isOnline = e.target.checked;
    const availability = isOnline ? 'online' : 'offline';
    
    try {
        const result = await apiCall('/driver/toggle-availability', 'POST', {
            availability: availability
        });
        
        document.getElementById('statusText').textContent = availability.toUpperCase();
        showAlert(result.message, 'success');
        
        if (isOnline) {
            // Update location when going online
            updateDriverLocation();
        }
    } catch (error) {
        console.error('Availability toggle error:', error);
        e.target.checked = !isOnline; // Revert toggle
    }
}

// Start tracking driver location
function startLocationTracking() {
    if (!navigator.geolocation) {
        console.error('Geolocation not supported');
        return;
    }
    
    // Get current position
    navigator.geolocation.getCurrentPosition(
        function(position) {
            currentLocation = {
                lat: position.coords.latitude,
                lng: position.coords.longitude
            };
            updateDriverLocation();
        },
        function(error) {
            console.error('Location error:', error);
        }
    );
    
    // Watch position changes
    locationWatchId = navigator.geolocation.watchPosition(
        function(position) {
            currentLocation = {
                lat: position.coords.latitude,
                lng: position.coords.longitude
            };
            
            // Update location every 30 seconds
            if (!window.lastLocationUpdate || Date.now() - window.lastLocationUpdate > 30000) {
                updateDriverLocation();
                window.lastLocationUpdate = Date.now();
            }
        },
        function(error) {
            console.error('Location watch error:', error);
        },
        {
            enableHighAccuracy: true,
            maximumAge: 30000,
            timeout: 27000
        }
    );
}

// Update driver location on server
async function updateDriverLocation() {
    try {
        await apiCall('/driver/update-location', 'POST', {
            latitude: currentLocation.lat,
            longitude: currentLocation.lng
        });
        console.log('Location updated successfully');
    } catch (error) {
        console.error('Location update error:', error);
    }
}

// Refresh ride requests
async function refreshRequests() {
    try {
        const result = await apiCall('/driver/get-ride-requests');
        
        const listContainer = document.getElementById('rideRequestsList');
        if (!listContainer) return;
        
        if (result.rides.length === 0) {
            listContainer.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-inbox"></i>
                    <p>No ride requests at the moment</p>
                    <small>Turn on availability to receive requests</small>
                </div>
            `;
        } else {
            listContainer.innerHTML = result.rides.map(ride => `
                <div class="ride-request-card">
                    <div class="ride-details">
                        <p><strong>Rider:</strong> ${ride.rider_name}</p>
                        <p><strong>From:</strong> ${ride.start_location}</p>
                        <p><strong>To:</strong> ${ride.end_location}</p>
                        <p><strong>Vehicle:</strong> ${ride.vehicle_type}</p>
                        <p><strong>Fare:</strong> ₹${ride.fare}</p>
                        <p><strong>Distance:</strong> ${ride.distance} km</p>
                    </div>
                    <div class="ride-actions">
                        <button class="btn btn-primary" onclick="acceptRide(${ride.ride_id})">
                            <i class="fas fa-check"></i> Accept
                        </button>
                    </div>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('Refresh requests error:', error);
    }
}

// Accept ride
async function acceptRide(rideId) {
    if (!confirmAction('Accept this ride request?')) {
        return;
    }
    
    try {
        const result = await apiCall(`/driver/accept-ride/${rideId}`, 'POST');
        showAlert(result.message, 'success');
        
        // Reload page to show active ride
        setTimeout(() => {
            window.location.reload();
        }, 1500);
    } catch (error) {
        console.error('Accept ride error:', error);
    }
}

// Complete ride
async function completeRide(rideId) {
    console.log('Complete ride clicked for ride:', rideId);
    
    if (!confirmAction('Mark this ride as completed? The rider will be charged ₹' + (document.querySelector('.ride-info p:nth-child(6)') ? document.querySelector('.ride-info p:nth-child(6)').textContent.split('₹')[1] : '0'))) {
        return;
    }
    
    // Disable button to prevent double clicks
    const completeBtn = document.getElementById('completeBtn');
    const cancelBtn = document.getElementById('cancelBtn');
    
    if (completeBtn) {
        completeBtn.disabled = true;
        completeBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
    }
    
    if (cancelBtn) {
        cancelBtn.disabled = true;
    }
    
    try {
        console.log('Calling API to complete ride...');
        const result = await apiCall(`/driver/complete-ride/${rideId}`, 'POST');
        
        console.log('API response:', result);
        
        // Show success message
        const completeMsg = document.getElementById('rideCompleteMessage');
        if (completeMsg) {
            completeMsg.style.display = 'block';
        }
        
        showAlert(result.message + ' Updating your earnings...', 'success');
        
        // Hide active ride card with fade effect
        const activeCard = document.getElementById('activeRideCard');
        if (activeCard) {
            activeCard.style.transition = 'opacity 0.5s';
            activeCard.style.opacity = '0.5';
        }
        
        // Update stats immediately
        console.log('Updating daily stats...');
        await updateDailyStats();
        
        // Redirect to dashboard after 3 seconds
        setTimeout(() => {
            console.log('Redirecting to dashboard...');
            window.location.href = '/driver/dashboard';
        }, 3000);
        
    } catch (error) {
        console.error('Complete ride error:', error);
        showAlert('Failed to complete ride: ' + error.message, 'danger');
        
        // Re-enable buttons on error
        if (completeBtn) {
            completeBtn.disabled = false;
            completeBtn.innerHTML = '<i class="fas fa-check-circle"></i> Complete Ride';
        }
        if (cancelBtn) {
            cancelBtn.disabled = false;
        }
    }
}

// Cancel ride
async function cancelRide(rideId) {
    console.log('Cancel ride clicked for ride:', rideId);
    
    if (!confirmAction('Are you sure you want to cancel this ride?')) {
        return;
    }
    
    // Disable buttons
    const completeBtn = document.getElementById('completeBtn');
    const cancelBtn = document.getElementById('cancelBtn');
    
    if (completeBtn) {
        completeBtn.disabled = true;
    }
    
    if (cancelBtn) {
        cancelBtn.disabled = true;
        cancelBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Cancelling...';
    }
    
    try {
        console.log('Calling API to cancel ride...');
        const result = await apiCall(`/driver/cancel-ride/${rideId}`, 'POST');
        
        console.log('API response:', result);
        
        showAlert(result.message, 'info');
        
        // Hide active ride card
        const activeCard = document.getElementById('activeRideCard');
        if (activeCard) {
            activeCard.style.transition = 'opacity 0.5s';
            activeCard.style.opacity = '0.5';
        }
        
        // Redirect to dashboard after 2 seconds
        setTimeout(() => {
            console.log('Redirecting to dashboard...');
            window.location.href = '/driver/dashboard';
        }, 2000);
        
    } catch (error) {
        console.error('Cancel ride error:', error);
        showAlert('Failed to cancel ride: ' + error.message, 'danger');
        
        // Re-enable buttons on error
        if (completeBtn) {
            completeBtn.disabled = false;
        }
        if (cancelBtn) {
            cancelBtn.disabled = false;
            cancelBtn.innerHTML = '<i class="fas fa-times-circle"></i> Cancel Ride';
        }
    }
}

// Update daily stats with 24-hour reset
async function updateDailyStats() {
    try {
        const result = await apiCall('/driver/get-daily-stats');
        
        if (result.success) {
            // Update TODAY's stats
            const todayRides = document.getElementById('todayRides');
            const todayEarnings = document.getElementById('todayEarnings');
            const onlineTime = document.getElementById('onlineTime');
            
            if (todayRides) {
                todayRides.textContent = result.today.rides;
                
                // Add animation when value changes
                todayRides.classList.add('stat-update');
                setTimeout(() => todayRides.classList.remove('stat-update'), 500);
            }
            
            if (todayEarnings) {
                todayEarnings.textContent = `₹${result.today.earnings.toFixed(2)}`;
                
                // Add animation
                todayEarnings.classList.add('stat-update');
                setTimeout(() => todayEarnings.classList.remove('stat-update'), 500);
            }
            
            if (onlineTime) {
                onlineTime.textContent = result.online_time;
            }
            
            // Update comparison indicators if elements exist
            const earningsChange = document.getElementById('earningsChange');
            if (earningsChange) {
                const change = result.earnings_change;
                if (change > 0) {
                    earningsChange.innerHTML = `<i class="fas fa-arrow-up"></i> +${change}%`;
                    earningsChange.style.color = '#10B981';
                } else if (change < 0) {
                    earningsChange.innerHTML = `<i class="fas fa-arrow-down"></i> ${change}%`;
                    earningsChange.style.color = '#EF4444';
                } else {
                    earningsChange.innerHTML = `<i class="fas fa-minus"></i> 0%`;
                    earningsChange.style.color = '#6B7280';
                }
            }
            
            // Update last updated time
            const lastUpdated = document.getElementById('lastUpdated');
            if (lastUpdated) {
                lastUpdated.textContent = `Last updated: ${result.last_updated}`;
            }
            
            console.log('Daily stats updated:', {
                date: result.today.date,
                rides: result.today.rides,
                earnings: result.today.earnings,
                change: result.earnings_change + '%'
            });
        }
    } catch (error) {
        console.error('Failed to update stats:', error);
    }
}

// Cleanup on page unload
window.addEventListener('beforeunload', function() {
    if (locationWatchId) {
        navigator.geolocation.clearWatch(locationWatchId);
    }
});
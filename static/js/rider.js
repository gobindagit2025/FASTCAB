// Rider Dashboard JavaScript

let map;
let startMarker, endMarker;
let routeLine;
let fareData = null; // Initialize globally

// Initialize map
function initMap() {
    // Default to Pune, India coordinates
    map = L.map('map').setView([18.5204, 73.8567], 13);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors'
    }).addTo(map);
    
    // Try to get user's current location
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(function(position) {
            const userLat = position.coords.latitude;
            const userLng = position.coords.longitude;
            map.setView([userLat, userLng], 13);
        });
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    // Only initialize map if on booking page
    if (document.getElementById('map')) {
        initMap();
    }
    
    // Setup location autocomplete
    setupLocationAutocomplete('startLocation', 'start');
    setupLocationAutocomplete('endLocation', 'end');
    
    // Setup booking form
    const bookingForm = document.getElementById('bookingForm');
    if (bookingForm) {
        bookingForm.addEventListener('submit', handleBooking);
    }
    
    // Reset fare when locations or vehicle type changes
    const startInput = document.getElementById('startLocation');
    const endInput = document.getElementById('endLocation');
    const vehicleInputs = document.querySelectorAll('input[name="vehicleType"]');
    
    if (startInput) {
        startInput.addEventListener('input', resetFareData);
    }
    if (endInput) {
        endInput.addEventListener('input', resetFareData);
    }
    vehicleInputs.forEach(input => {
        input.addEventListener('change', resetFareData);
    });
    
    // Check for active ride and poll status
    if (typeof activeRide !== 'undefined' && activeRide) {
        pollRideStatus(activeRide.ride_id);
    }
});

// Reset fare data when inputs change
function resetFareData() {
    fareData = null;
    const fareEstimate = document.getElementById('fareEstimate');
    if (fareEstimate) {
        fareEstimate.style.display = 'none';
    }
    
    const confirmBtn = document.getElementById('confirmBtn');
    if (confirmBtn) {
        confirmBtn.disabled = true;
        confirmBtn.style.opacity = '0.5';
        confirmBtn.style.cursor = 'not-allowed';
    }
    
    const hint = document.getElementById('confirmHint');
    if (hint) {
        hint.style.display = 'block';
    }
}

// Setup location autocomplete (simple version using Nominatim)
function setupLocationAutocomplete(inputId, type) {
    const input = document.getElementById(inputId);
    if (!input) return;
    
    const searchLocation = debounce(async function(query) {
        if (query.length < 3) return;
        
        try {
            const response = await fetch(
                `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(query)}&limit=5`
            );
            const results = await response.json();
            
            showAutocompleteResults(input, results, type);
        } catch (error) {
            console.error('Geocoding error:', error);
        }
    }, 500);
    
    input.addEventListener('input', function(e) {
        searchLocation(e.target.value);
    });
}

// Show autocomplete results
function showAutocompleteResults(input, results, type) {
    // Remove existing dropdown
    const existingDropdown = input.nextElementSibling;
    if (existingDropdown && existingDropdown.classList.contains('autocomplete-dropdown')) {
        existingDropdown.remove();
    }
    
    if (results.length === 0) return;
    
    // Create dropdown
    const dropdown = document.createElement('div');
    dropdown.className = 'autocomplete-dropdown';
    
    results.forEach(result => {
        const item = document.createElement('div');
        item.className = 'autocomplete-item';
        item.innerHTML = `<i class="fas fa-map-marker-alt"></i> ${result.display_name}`;
        
        item.addEventListener('click', function() {
            input.value = result.display_name;
            
            // Store coordinates
            if (type === 'start') {
                document.getElementById('startLat').value = result.lat;
                document.getElementById('startLng').value = result.lon;
                addMarker(result.lat, result.lon, 'start');
            } else {
                document.getElementById('endLat').value = result.lat;
                document.getElementById('endLng').value = result.lon;
                addMarker(result.lat, result.lon, 'end');
            }
            
            dropdown.remove();
            
            // Draw route if both locations are set
            if (document.getElementById('startLat').value && document.getElementById('endLat').value) {
                drawRoute();
            }
        });
        
        dropdown.appendChild(item);
    });
    
    input.parentNode.appendChild(dropdown);
    
    // Close dropdown when clicking outside
    document.addEventListener('click', function closeDropdown(e) {
        if (!input.contains(e.target) && !dropdown.contains(e.target)) {
            dropdown.remove();
            document.removeEventListener('click', closeDropdown);
        }
    });
}

// Add marker to map
function addMarker(lat, lng, type) {
    const latLng = [parseFloat(lat), parseFloat(lng)];
    
    if (type === 'start') {
        if (startMarker) {
            map.removeLayer(startMarker);
        }
        
        // Create custom green icon for pickup
        const startIcon = L.divIcon({
            className: 'custom-div-icon',
            html: `<div style="background-color: #10B981; width: 35px; height: 35px; border-radius: 50%; display: flex; align-items: center; justify-content: center; border: 3px solid white; box-shadow: 0 2px 8px rgba(0,0,0,0.3);">
                      <i class="fas fa-circle" style="color: white; font-size: 10px;"></i>
                   </div>`,
            iconSize: [35, 35],
            iconAnchor: [17, 17]
        });
        
        startMarker = L.marker(latLng, { icon: startIcon })
            .addTo(map)
            .bindPopup('<b>Pickup Location</b><br>' + document.getElementById('startLocation').value)
            .openPopup();
        
        map.setView(latLng, 13);
    } else if (type === 'end') {
        if (endMarker) {
            map.removeLayer(endMarker);
        }
        
        // Create custom red icon for destination
        const endIcon = L.divIcon({
            className: 'custom-div-icon',
            html: `<div style="background-color: #EF4444; width: 40px; height: 40px; border-radius: 50% 50% 50% 0; display: flex; align-items: center; justify-content: center; border: 3px solid white; box-shadow: 0 2px 8px rgba(0,0,0,0.3); transform: rotate(-45deg);">
                      <i class="fas fa-map-marker-alt" style="color: white; font-size: 18px; transform: rotate(45deg);"></i>
                   </div>`,
            iconSize: [40, 40],
            iconAnchor: [20, 40]
        });
        
        endMarker = L.marker(latLng, { icon: endIcon })
            .addTo(map)
            .bindPopup('<b>Drop-off Location</b><br>' + document.getElementById('endLocation').value);
    }
}

// Draw route between start and end using real roads
async function drawRoute() {
    const startLat = parseFloat(document.getElementById('startLat').value);
    const startLng = parseFloat(document.getElementById('startLng').value);
    const endLat = parseFloat(document.getElementById('endLat').value);
    const endLng = parseFloat(document.getElementById('endLng').value);
    
    // Remove existing route and decorator
    if (routeLine) {
        map.removeLayer(routeLine);
    }
    if (window.routeDecorator) {
        map.removeLayer(window.routeDecorator);
    }
    
    try {
        // Fetch real route from OSRM API
        const response = await fetch(
            `https://router.project-osrm.org/route/v1/driving/${startLng},${startLat};${endLng},${endLat}?overview=full&geometries=geojson`
        );
        
        const data = await response.json();
        
        if (data.code === 'Ok' && data.routes && data.routes.length > 0) {
            const route = data.routes[0];
            const coordinates = route.geometry.coordinates;
            
            // Convert coordinates from [lng, lat] to [lat, lng] for Leaflet
            const latLngs = coordinates.map(coord => [coord[1], coord[0]]);
            
            // Draw route on map with animated style
            routeLine = L.polyline(latLngs, {
                color: '#4F46E5',
                weight: 6,
                opacity: 0.8,
                smoothFactor: 1,
                lineJoin: 'round',
                lineCap: 'round'
            }).addTo(map);
            
            // Add arrow decorators to show direction (if library available)
            if (typeof L.polylineDecorator !== 'undefined') {
                const decorator = L.polylineDecorator(routeLine, {
                    patterns: [
                        {
                            offset: '10%',
                            repeat: 80,
                            symbol: L.Symbol.arrowHead({
                                pixelSize: 12,
                                polygon: false,
                                pathOptions: {
                                    stroke: true,
                                    weight: 3,
                                    color: '#4F46E5',
                                    opacity: 0.8
                                }
                            })
                        }
                    ]
                }).addTo(map);
                
                // Store decorator for later removal
                window.routeDecorator = decorator;
            }
            
            // Fit map to show entire route with padding
            const bounds = L.latLngBounds(latLngs);
            map.fitBounds(bounds, { 
                padding: [80, 80],
                maxZoom: 15
            });
            
            // Show route info
            const distance = (route.distance / 1000).toFixed(2); // Convert meters to km
            const duration = Math.round(route.duration / 60); // Convert seconds to minutes
            
            console.log(`Route: ${distance} km, ${duration} minutes via ${coordinates.length} points`);
            showAlert(`Route found: ${distance} km, approximately ${duration} minutes`, 'success');
        } else {
            // Fallback to straight line if routing fails
            drawStraightLine(startLat, startLng, endLat, endLng);
            showAlert('Using straight line estimate (road routing unavailable)', 'warning');
        }
    } catch (error) {
        console.error('Routing error:', error);
        // Fallback to straight line
        drawStraightLine(startLat, startLng, endLat, endLng);
        showAlert('Using straight line estimate (road routing unavailable)', 'warning');
    }
}

// Fallback function for straight line
function drawStraightLine(startLat, startLng, endLat, endLng) {
    routeLine = L.polyline([
        [startLat, startLng],
        [endLat, endLng]
    ], {
        color: '#4F46E5',
        weight: 4,
        opacity: 0.7,
        dashArray: '10, 10' // Dashed line to indicate it's not actual route
    }).addTo(map);
    
    // Fit map to show both markers
    const bounds = L.latLngBounds([
        [startLat, startLng],
        [endLat, endLng]
    ]);
    map.fitBounds(bounds, { padding: [50, 50] });
}

// Calculate fare
async function calculateFare() {
    const startLat = document.getElementById('startLat').value;
    const startLng = document.getElementById('startLng').value;
    const endLat = document.getElementById('endLat').value;
    const endLng = document.getElementById('endLng').value;
    const vehicleType = document.querySelector('input[name="vehicleType"]:checked').value;
    
    if (!startLat || !startLng || !endLat || !endLng) {
        showAlert('Please select both pickup and drop-off locations', 'warning');
        return;
    }
    
    // Show loading
    const fareEstimate = document.getElementById('fareEstimate');
    fareEstimate.style.display = 'block';
    document.getElementById('distanceText').textContent = 'Calculating...';
    document.getElementById('timeText').textContent = 'Calculating...';
    document.getElementById('fareAmount').textContent = '...';
    
    try {
        // Try to get real road distance from OSRM
        let distance, duration;
        
        try {
            const response = await fetch(
                `https://router.project-osrm.org/route/v1/driving/${startLng},${startLat};${endLng},${endLat}?overview=false`
            );
            const routeData = await response.json();
            
            if (routeData.code === 'Ok' && routeData.routes && routeData.routes.length > 0) {
                // Use real road distance
                distance = parseFloat((routeData.routes[0].distance / 1000).toFixed(2)); // meters to km
                duration = Math.round(routeData.routes[0].duration / 60); // seconds to minutes
                console.log('Using real road distance:', distance, 'km');
            } else {
                throw new Error('OSRM routing failed');
            }
        } catch (osrmError) {
            console.log('OSRM unavailable, using backend calculation');
            // Fallback to backend calculation
            const data = await apiCall('/rider/calculate-fare', 'POST', {
                start_lat: startLat,
                start_lng: startLng,
                end_lat: endLat,
                end_lng: endLng,
                vehicle_type: vehicleType
            });
            
            distance = parseFloat(data.distance);
            duration = parseInt(data.estimated_time);
        }
        
        // Calculate fare using backend with the real distance
        const backendData = await apiCall('/rider/calculate-fare', 'POST', {
            start_lat: startLat,
            start_lng: startLng,
            end_lat: endLat,
            end_lng: endLng,
            vehicle_type: vehicleType,
            distance: distance  // Send the real road distance
        });
        
        // Store fare data globally
        fareData = {
            distance: distance,
            estimated_time: duration,
            fare: backendData.fare,
            vehicle_type: vehicleType
        };
        
        console.log('Fare data stored:', fareData);
        
        // Display fare estimate
        document.getElementById('distanceText').textContent = distance;
        document.getElementById('timeText').textContent = duration;
        document.getElementById('fareAmount').textContent = backendData.fare;
        document.getElementById('fareEstimate').style.display = 'block';
        
        // Enable confirm button with visual feedback
        const confirmBtn = document.getElementById('confirmBtn');
        confirmBtn.disabled = false;
        confirmBtn.style.opacity = '1';
        confirmBtn.style.cursor = 'pointer';
        
        // Hide hint message
        const hint = document.getElementById('confirmHint');
        if (hint) {
            hint.style.display = 'none';
        }
        
        showAlert('Fare calculated successfully! You can now confirm your ride.', 'success');
    } catch (error) {
        console.error('Fare calculation error:', error);
        document.getElementById('fareEstimate').style.display = 'none';
        document.getElementById('confirmBtn').disabled = true;
        fareData = null;
        showAlert('Failed to calculate fare. Please try again.', 'danger');
    }
}

// Handle booking submission
async function handleBooking(e) {
    e.preventDefault();
    
    // Validate fare data exists
    if (!fareData || !fareData.distance || !fareData.fare) {
        showAlert('Please calculate fare first by clicking "Calculate Fare" button', 'warning');
        document.getElementById('confirmBtn').disabled = true;
        return;
    }
    
    console.log('Booking with fare data:', fareData);
    
    const bookingData = {
        start_location: document.getElementById('startLocation').value,
        start_lat: document.getElementById('startLat').value,
        start_lng: document.getElementById('startLng').value,
        end_location: document.getElementById('endLocation').value,
        end_lat: document.getElementById('endLat').value,
        end_lng: document.getElementById('endLng').value,
        vehicle_type: document.querySelector('input[name="vehicleType"]:checked').value,
        payment_type: document.getElementById('paymentType').value,
        distance: fareData.distance,
        fare: fareData.fare
    };
    
    console.log('Submitting booking:', bookingData);
    
    try {
        const result = await apiCall('/rider/confirm-ride', 'POST', bookingData);
        
        showAlert(result.message, 'success');
        
        // Reset fare data
        fareData = null;
        
        // Redirect to dashboard
        setTimeout(() => {
            window.location.href = '/rider/dashboard';
        }, 2000);
    } catch (error) {
        console.error('Booking error:', error);
        showAlert('Failed to book ride. Please try again.', 'danger');
    }
}

// Poll ride status
function pollRideStatus(rideId) {
    const interval = setInterval(async () => {
        try {
            const result = await apiCall(`/rider/check-ride-status/${rideId}`);
            
            if (result.status === 'confirmed') {
                showAlert('Driver accepted your ride!', 'success');
                clearInterval(interval);
                setTimeout(() => {
                    window.location.href = '/rider/dashboard';
                }, 2000);
            } else if (result.status === 'cancelled') {
                showAlert('Ride was cancelled. You can book a new ride.', 'info');
                clearInterval(interval);
                setTimeout(() => {
                    window.location.href = '/rider/dashboard';
                }, 2000);
            } else if (result.status === 'completed') {
                showAlert('Ride completed! Thank you for using our service.', 'success');
                clearInterval(interval);
                setTimeout(() => {
                    window.location.href = '/rider/dashboard';
                }, 2000);
            }
        } catch (error) {
            console.error('Status check error:', error);
            clearInterval(interval);
        }
    }, 3000); // Poll every 3 seconds (faster updates)
    
    // Store interval ID to clear it when user leaves page
    window.rideStatusInterval = interval;
}

// Clear interval when page unloads
window.addEventListener('beforeunload', function() {
    if (window.rideStatusInterval) {
        clearInterval(window.rideStatusInterval);
    }
});

// Refresh ride status manually
async function refreshRideStatus(rideId) {
    try {
        const result = await apiCall(`/rider/check-ride-status/${rideId}`);
        
        // Update status badge
        const statusBadge = document.getElementById('rideStatus');
        if (statusBadge) {
            statusBadge.textContent = result.status.toUpperCase();
            statusBadge.className = `status-badge status-${result.status}`;
        }
        
        showAlert(`Current status: ${result.status}`, 'info');
        
        // If ride is completed or cancelled, redirect to dashboard
        if (result.status === 'completed') {
            showAlert('Ride completed! You can book a new ride now.', 'success');
            setTimeout(() => {
                window.location.href = '/rider/dashboard';
            }, 2000);
        } else if (result.status === 'cancelled') {
            showAlert('Ride was cancelled. Redirecting to dashboard...', 'info');
            setTimeout(() => {
                window.location.href = '/rider/dashboard';
            }, 2000);
        } else if (result.status === 'confirmed' && result.driver_name) {
            showAlert(`Driver ${result.driver_name} is on the way!`, 'success');
            setTimeout(() => {
                window.location.reload();
            }, 1000);
        }
    } catch (error) {
        console.error('Status refresh error:', error);
    }
}

// Cancel ride
async function cancelRide(rideId) {
    if (!confirmAction('Are you sure you want to cancel this ride?')) {
        return;
    }
    
    try {
        const result = await apiCall(`/rider/cancel-ride/${rideId}`, 'POST');
        showAlert(result.message, 'success');
        setTimeout(() => location.reload(), 1500);
    } catch (error) {
        console.error('Cancel error:', error);
    }
}
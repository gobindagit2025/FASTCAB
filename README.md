# 🚖 Taxi Booking Web Application

A complete taxi booking system built with Flask, SQLite3, HTML, CSS, and JavaScript. Features separate dashboards for riders and drivers with real-time ride tracking and management.

## 📋 Features

### For Riders
- 🔐 User registration and authentication
- 📍 Location-based ride booking with map integration
- 🚗 Multiple vehicle type options (Bike, Mini, Sedan, SUV)
- 💳 Multiple payment methods (Cash, Card, Online)
- 💰 Real-time fare calculation
- 📊 Ride history and status tracking
- 🗺️ Interactive map with route visualization

### For Drivers
- 🔐 Separate driver registration and login
- 📱 Real-time ride request notifications
- ✅ Accept/Decline ride requests
- 🎯 Location tracking and availability toggle
- 💵 Earnings tracking
- 📈 Ride history and statistics
- 🚦 Online/Offline status management

### Admin Features
- 👥 User management (Riders & Drivers)
- 🚕 Ride monitoring and management
- 📊 System analytics and reports

## 🛠️ Tech Stack

- **Backend**: Python Flask 3.0
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Maps**: Leaflet.js + OpenStreetMap
- **Icons**: Font Awesome 6.4
- **Authentication**: Flask Sessions with Werkzeug Security

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone or Download the Project

```bash
# If using Git
git clone <repository-url>
cd taxi-booking-app

# Or download and extract the ZIP file
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables (Optional)

Create a `.env` file in the root directory:

```env
FLASK_SECRET_KEY=your-secret-key-here
GOOGLE_MAPS_API_KEY=your-google-maps-api-key (optional)
DATABASE_PATH=taxi_booking.db
```

### Step 5: Initialize Database

```bash
python database/init_db.py
```

This will create the database and insert sample users.

### Step 6: Run the Application

```bash
python app.py
```

The application will be available at: `http://127.0.0.1:5000`

## 👤 Demo Credentials

### Rider Account
- **Email**: rider@example.com
- **Password**: rider123

### Driver Account
- **Email**: driver@example.com
- **Password**: driver123

## 📁 Project Structure

```
taxi-booking-app/
│
├── app.py                      # Main Flask application
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
│
├── database/
│   ├── schema.sql             # Database schema
│   └── init_db.py             # Database initialization
│
├── models/
│   ├── user.py                # User model
│   ├── ride.py                # Ride model
│   └── driver_location.py     # Driver location model
│
├── routes/
│   ├── auth.py                # Authentication routes
│   ├── rider.py               # Rider routes
│   └── driver.py              # Driver routes
│
├── utils/
│   ├── auth_helper.py         # Authentication utilities
│   ├── distance_calculator.py # Distance & fare calculation
│   └── notification.py        # Notification system
│
├── static/
│   ├── css/
│   │   ├── style.css          # Main stylesheet
│   │   ├── dashboard.css      # Dashboard styles
│   │   ├── auth.css           # Authentication styles
│   │   └── map.css            # Map styles
│   │
│   └── js/
│       ├── main.js            # Main JavaScript
│       ├── map.js             # Map integration
│       ├── rider.js           # Rider functionality
│       └── driver.js          # Driver functionality
│
└── templates/
    ├── base.html              # Base template
    ├── index.html             # Homepage
    │
    ├── auth/
    │   ├── login.html
    │   ├── register.html
    │   └── forgot_password.html
    │
    ├── rider/
    │   ├── dashboard.html
    │   └── ride_history.html
    │
    ├── driver/
    │   ├── dashboard.html
    │   └── ride_history.html
    │
    └── shared/
        └── help.html
```

## 🔧 Configuration

### Fare Calculation Settings

Edit `config.py` to customize fare rates:

```python
FARE_RATES = {
    'bike': 10,      # Rs. 10 per km
    'mini': 15,      # Rs. 15 per km
    'sedan': 20,     # Rs. 20 per km
    'suv': 25        # Rs. 25 per km
}

BASE_FARE = {
    'bike': 20,
    'mini': 30,
    'sedan': 50,
    'suv': 70
}
```

## 🗺️ Map Integration

The application uses Leaflet.js with OpenStreetMap (free, no API key required). To use Google Maps instead:

1. Get a Google Maps API key from [Google Cloud Console](https://console.cloud.google.com/)
2. Enable: Maps JavaScript API, Geocoding API, Directions API, Places API
3. Add the API key to `.env` file
4. Update the map initialization code in `static/js/map.js`

## 🚀 Usage Guide

### For Riders

1. **Register/Login**: Create an account or login with existing credentials
2. **Book a Ride**:
   - Enter pickup location (with autocomplete)
   - Enter drop-off location
   - Select vehicle type
   - Choose payment method
   - Click "Calculate Fare"
   - Confirm booking
3. **Track Ride**: View ride status (Pending → Confirmed → Completed)
4. **View History**: Check past rides and receipts

### For Drivers

1. **Register/Login**: Create a driver account or login
2. **Go Online**: Toggle availability to start receiving requests
3. **Accept Rides**:
   - View ride requests with details
   - Accept or decline based on preference
4. **Complete Rides**: Navigate to pickup, complete trip, mark as done
5. **Track Earnings**: View ride history and total earnings

## 🔐 Security Features

- Password hashing using Werkzeug Security
- Session-based authentication
- CSRF protection
- SQL injection prevention
- Role-based access control
- Secure cookie configuration

## 🐛 Troubleshooting

### Database Issues
```bash
# Reset database
rm taxi_booking.db
python database/init_db.py
```

### Port Already in Use
```bash
# Change port in app.py
app.run(debug=True, port=5001)
```

### Module Not Found Error
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

## 📈 Future Enhancements

- [ ] Real-time chat between rider and driver
- [ ] Push notifications for ride updates
- [ ] Rating and review system
- [ ] Admin panel for system management
- [ ] Payment gateway integration
- [ ] Ride scheduling feature
- [ ] Driver verification system
- [ ] Promo codes and discounts
- [ ] Multi-language support

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is open source and available under the MIT License.

## 📧 Support

For issues and questions:
- Email: support@taxibook.com
- GitHub Issues: [Create an issue]

## 👨‍💻 Developer

Developed with ❤️ for learning and demonstration purposes.

---

**Note**: This is a demonstration project. For production use, implement additional security measures, error handling, and testing.
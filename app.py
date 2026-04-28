"""
Main Flask Application for Taxi Booking System
Run: python app.py
"""

from flask import Flask, render_template, session, redirect, url_for
from config import config
import os

# Import routes
from routes.auth import auth_bp
from routes.rider import rider_bp
from routes.driver import driver_bp

# Initialize database
from database.init_db import init_database

def create_app(config_name='development'):
    """Create and configure Flask application"""
    
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize database if not exists
    if not os.path.exists(app.config['DATABASE_PATH']):
        print("🔧 Initializing database...")
        init_database(app.config['DATABASE_PATH'])
    
    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(rider_bp, url_prefix='/rider')
    app.register_blueprint(driver_bp, url_prefix='/driver')
    
    # Home/Dashboard route
    @app.route('/')
    def index():
        """Homepage - redirects based on user role"""
        if 'user_id' in session:
            if session.get('role') == 'rider':
                return redirect(url_for('rider.dashboard'))
            elif session.get('role') == 'driver':
                return redirect(url_for('driver.dashboard'))
        return render_template('index.html')
    
    # Help page
    @app.route('/help')
    def help_page():
        """Help and support page"""
        return render_template('shared/help.html')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return render_template('shared/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return render_template('shared/500.html'), 500
    
    # Template context processor
    @app.context_processor
    def inject_user():
        """Inject user data into all templates"""
        return {
            'current_user': {
                'id': session.get('user_id'),
                'name': session.get('user_name'),
                'email': session.get('user_email'),
                'role': session.get('role')
            } if 'user_id' in session else None
        }
    
    return app

if __name__ == '__main__':
    app = create_app()
    print("\n" + "="*50)
    print("🚖 Taxi Booking Application Started")
    print("="*50)
    print("📱 Access the application at: http://127.0.0.1:5000")
    print("👤 Sample Credentials:")
    print("   Rider: rider@example.com / rider123")
    print("   Driver: driver@example.com / driver123")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
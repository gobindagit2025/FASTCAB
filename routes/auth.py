"""
Authentication routes for login, register, logout
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.user import User
from utils.auth_helper import logout_required
import re

auth_bp = Blueprint('auth', __name__)
user_model = User()

@auth_bp.route('/login', methods=['GET', 'POST'])
@logout_required
def login():
    """Login page and handler"""
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        # Validate inputs
        if not email or not password:
            flash('Please provide email and password', 'danger')
            return render_template('auth/login.html')
        
        # Verify credentials
        result = user_model.verify_user(email, password)
        
        if result['success']:
            user = result['user']
            # Set session
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_email'] = user['email']
            session['role'] = user['role']
            session.permanent = True
            
            flash(f"Welcome back, {user['name']}!", 'success')
            
            # Redirect based on role
            if user['role'] == 'rider':
                return redirect(url_for('rider.dashboard'))
            else:
                return redirect(url_for('driver.dashboard'))
        else:
            flash('Invalid email or password', 'danger')
    
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
@logout_required
def register():
    """Registration page and handler"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        phone = request.form.get('phone', '').strip()
        role = request.form.get('role', 'rider')
        
        # Validation
        errors = []
        
        if not name or len(name) < 3:
            errors.append('Name must be at least 3 characters')
        
        if not email or not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            errors.append('Invalid email address')
        
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters')
        
        if password != confirm_password:
            errors.append('Passwords do not match')
        
        if not phone or not re.match(r'^\d{10}$', phone):
            errors.append('Phone must be 10 digits')
        
        if role not in ['rider', 'driver']:
            errors.append('Invalid role selected')
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('auth/register.html')
        
        # Create user
        result = user_model.create_user(name, email, password, phone, role)
        
        if result['success']:
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash(result.get('error', 'Registration failed'), 'danger')
    
    return render_template('auth/register.html')

@auth_bp.route('/logout')
def logout():
    """Logout handler"""
    session.clear()
    flash('You have been logged out successfully', 'info')
    return redirect(url_for('index'))

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
@logout_required
def forgot_password():
    """Forgot password page and handler"""
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not email:
            flash('Please provide your email', 'danger')
            return render_template('auth/forgot_password.html')
        
        # Check if user exists
        user = user_model.get_user_by_email(email)
        if not user:
            flash('Email not found', 'danger')
            return render_template('auth/forgot_password.html')
        
        if not new_password or len(new_password) < 6:
            flash('Password must be at least 6 characters', 'danger')
            return render_template('auth/forgot_password.html')
        
        if new_password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('auth/forgot_password.html')
        
        # Update password
        result = user_model.update_password(email, new_password)
        
        if result['success']:
            flash('Password updated successfully! Please login.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('Failed to update password', 'danger')
    
    return render_template('auth/forgot_password.html')
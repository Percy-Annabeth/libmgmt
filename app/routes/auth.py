from flask import Blueprint, request, jsonify, redirect, url_for, session
from app import db
from app.models import User
from app.auth.jwt_handler import create_access_token, create_refresh_token
from app.auth.oauth import oauth, get_google_user_info, get_github_user_info
from app.utils.email_handler import send_welcome_email

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register new user with email/password"""
    data = request.get_json()
    
    email = data.get('email', '').strip().lower()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    full_name = data.get('full_name', '').strip()
    
    if not email or not username or not password:
        return jsonify({'message': 'Email, username, and password are required'}), 400
    
    # Check if user exists
    if User.query.filter_by(email=email).first():
        return jsonify({'message': 'Email already registered'}), 400
    
    if User.query.filter_by(username=username).first():
        return jsonify({'message': 'Username already taken'}), 400
    
    # Create user
    user = User(
        email=email,
        username=username,
        full_name=full_name,
        role='user'
    )
    user.set_password(password)
    
    db.session.add(user)
    db.session.commit()
    
    # Send welcome email
    send_welcome_email(user)
    
    # Create tokens
    access_token = create_access_token(user.id, user.role)
    refresh_token = create_refresh_token(user.id)
    
    return jsonify({
        'message': 'Registration successful',
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': user.to_dict()
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login with email/password"""
    data = request.get_json()
    
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({'message': 'Email and password are required'}), 400
    
    user = User.query.filter_by(email=email).first()
    
    if not user or not user.check_password(password):
        return jsonify({'message': 'Invalid email or password'}), 401
    
    if not user.is_active:
        return jsonify({'message': 'Account is inactive'}), 403
    
    # Create tokens
    access_token = create_access_token(user.id, user.role)
    refresh_token = create_refresh_token(user.id)
    
    return jsonify({
        'message': 'Login successful',
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': user.to_dict()
    }), 200

@auth_bp.route('/google', methods=['GET'])
def google_login():
    """Initiate Google OAuth login"""
    redirect_uri = url_for('auth.google_callback', _external=True)
    return oauth.google.authorize_redirect(redirect_uri)

@auth_bp.route('/google/callback', methods=['GET'])
def google_callback():
    """Handle Google OAuth callback"""
    try:
        token = oauth.google.authorize_access_token()
        user_info = get_google_user_info(token['access_token'])
        
        if not user_info:
            return jsonify({'message': 'Failed to get user info from Google'}), 400
        
        email = user_info.get('email')
        if not email:
            return jsonify({'message': 'Email not provided by Google'}), 400
        
        # Check if user exists
        user = User.query.filter_by(email=email).first()
        
        if not user:
            # Create new user
            user = User(
                email=email,
                username=email.split('@')[0],
                full_name=user_info.get('name'),
                oauth_provider='google',
                oauth_id=user_info.get('id'),
                profile_picture=user_info.get('picture'),
                role='user'
            )
            db.session.add(user)
            db.session.commit()
            
            send_welcome_email(user)
        else:
            # Update OAuth info if needed
            if not user.oauth_provider:
                user.oauth_provider = 'google'
                user.oauth_id = user_info.get('id')
                db.session.commit()
        
        # Create tokens
        access_token = create_access_token(user.id, user.role)
        refresh_token = create_refresh_token(user.id)
        
        # Return tokens (in production, redirect to frontend with tokens)
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'message': f'Authentication failed: {str(e)}'}), 400

@auth_bp.route('/github', methods=['GET'])
def github_login():
    """Initiate GitHub OAuth login"""
    redirect_uri = url_for('auth.github_callback', _external=True)
    return oauth.github.authorize_redirect(redirect_uri)

@auth_bp.route('/github/callback', methods=['GET'])
def github_callback():
    """Handle GitHub OAuth callback"""
    try:
        token = oauth.github.authorize_access_token()
        user_info = get_github_user_info(token['access_token'])
        
        if not user_info:
            return jsonify({'message': 'Failed to get user info from GitHub'}), 400
        
        email = user_info.get('email')
        if not email:
            return jsonify({'message': 'Email not provided by GitHub'}), 400
        
        # Check if user exists
        user = User.query.filter_by(email=email).first()
        
        if not user:
            # Create new user
            username = user_info.get('login', email.split('@')[0])
            # Ensure unique username
            base_username = username
            counter = 1
            while User.query.filter_by(username=username).first():
                username = f"{base_username}{counter}"
                counter += 1
            
            user = User(
                email=email,
                username=username,
                full_name=user_info.get('name'),
                oauth_provider='github',
                oauth_id=str(user_info.get('id')),
                profile_picture=user_info.get('avatar_url'),
                role='user'
            )
            db.session.add(user)
            db.session.commit()
            
            send_welcome_email(user)
        else:
            if not user.oauth_provider:
                user.oauth_provider = 'github'
                user.oauth_id = str(user_info.get('id'))
                db.session.commit()
        
        # Create tokens
        access_token = create_access_token(user.id, user.role)
        refresh_token = create_refresh_token(user.id)
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'message': f'Authentication failed: {str(e)}'}), 400

@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    """Get current user info"""
    from app.auth.jwt_handler import token_required
    
    @token_required
    def _get_user(current_user):
        return jsonify({'user': current_user.to_dict()}), 200
    
    return _get_user()
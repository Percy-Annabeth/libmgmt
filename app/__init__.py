from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail
from flask_cors import CORS
from config import Config

db = SQLAlchemy()
mail = Mail()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions
    db.init_app(app)
    mail.init_app(app)
    CORS(app)
    
    # Initialize OAuth
    from app.auth.oauth import init_oauth
    init_oauth(app)
    
    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.books import books_bp
    from app.routes.borrow import borrow_bp
    from app.routes.admin import admin_bp
    from app.routes.dashboard import dashboard_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(books_bp)
    app.register_blueprint(borrow_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(dashboard_bp)
    
    from app.routes.frontend import frontend_bp
    app.register_blueprint(frontend_bp)

    # Create database tables
    with app.app_context():
        db.create_all()
        
        # Create default super admin if not exists
        from app.models import User
        admin = User.query.filter_by(email='admin@library.com').first()
        if not admin:
            admin = User(
                email='admin@library.com',
                username='admin',
                full_name='Super Admin',
                role='super_admin'
            )
            admin.set_password('admin123')  # Change this in production!
            db.session.add(admin)
            db.session.commit()
            print("Default admin created: admin@library.com / admin123")
    
    # Initialize scheduler
    if app.config.get('SCHEDULER_API_ENABLED'):
        from app.utils.scheduler import init_scheduler
        init_scheduler(app)
    
    @app.route('/')
    def index():
        return {
            'message': 'Library Management System API',
            'version': '1.0',
            'endpoints': {
                'auth': '/api/auth',
                'books': '/api/books',
                'borrow': '/api/borrow',
                'admin': '/api/admin',
                'dashboard': '/api/dashboard'
            }
        }
    
    @app.route('/health')
    def health():
        return {'status': 'healthy'}, 200
    
    return app
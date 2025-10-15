# models/user.py
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255))
    full_name = db.Column(db.String(150))
    
    # OAuth fields
    oauth_provider = db.Column(db.String(20))  # 'google', 'github', or None
    oauth_id = db.Column(db.String(100))
    
    # Role: 'super_admin' or 'user'
    role = db.Column(db.String(20), default='user', nullable=False)
    
    # Profile
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    profile_picture = db.Column(db.String(255))
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    # borrowed_books: the BorrowRecord rows where this user is the borrower (BorrowRecord.user_id)
    borrowed_books = db.relationship(
        'BorrowRecord',
        foreign_keys='BorrowRecord.user_id',      # explicitly point to BorrowRecord.user_id
        back_populates='user',                    # matches BorrowRecord.user
        lazy='dynamic'
    )

    # approved_borrows: the BorrowRecord rows where this user approved/handled the request (BorrowRecord.approved_by)
    approved_borrows = db.relationship(
        'BorrowRecord',
        foreign_keys='BorrowRecord.approved_by',  # explicitly point to BorrowRecord.approved_by
        back_populates='admin',                   # matches BorrowRecord.admin
        lazy='dynamic'
    )

    reviews = db.relationship('Review', back_populates='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'super_admin'
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'username': self.username,
            'full_name': self.full_name,
            'role': self.role,
            'phone': self.phone,
            'address': self.address,
            'profile_picture': self.profile_picture,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'oauth_provider': self.oauth_provider
        }
    
    def __repr__(self):
        return f'<User {self.username}>'

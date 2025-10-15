from datetime import datetime
from app import db

class UploadLog(db.Model):
    __tablename__ = 'upload_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    uploaded_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    file_name = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(50))  # 'books' or 'users'
    
    # Status: 'processing', 'success', 'failed'
    status = db.Column(db.String(20), default='processing')
    
    records_processed = db.Column(db.Integer, default=0)
    records_success = db.Column(db.Integer, default=0)
    records_failed = db.Column(db.Integer, default=0)
    
    error_message = db.Column(db.Text)
    error_details = db.Column(db.JSON)  # Store row-level errors
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Relationships
    user = db.relationship('User', foreign_keys=[uploaded_by])
    
    def to_dict(self):
        return {
            'id': self.id,
            'uploaded_by': {
                'id': self.user.id,
                'username': self.user.username,
                'email': self.user.email
            },
            'file_name': self.file_name,
            'file_type': self.file_type,
            'status': self.status,
            'records_processed': self.records_processed,
            'records_success': self.records_success,
            'records_failed': self.records_failed,
            'error_message': self.error_message,
            'error_details': self.error_details,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }
    
    def __repr__(self):
        return f'<UploadLog {self.id} - {self.file_name}>'
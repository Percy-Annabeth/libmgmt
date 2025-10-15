# models/borrow.py
from datetime import datetime, timedelta
from app import db
from config import Config

class BorrowRecord(db.Model):
    __tablename__ = 'borrow_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    
    # Status: 'requested', 'approved', 'rejected', 'borrowed', 'returned', 'overdue'
    status = db.Column(db.String(20), default='requested', nullable=False)
    
    request_date = db.Column(db.DateTime, default=datetime.utcnow)
    borrow_date = db.Column(db.DateTime)
    due_date = db.Column(db.DateTime)
    return_date = db.Column(db.DateTime)
    
    # Fines
    fine_amount = db.Column(db.Float, default=0.0)
    fine_paid = db.Column(db.Boolean, default=False)
    
    # Admin notes
    admin_notes = db.Column(db.Text)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    # 'user' is the borrower (mapped via user_id)
    user = db.relationship(
        'User',
        foreign_keys=[user_id],
        back_populates='borrowed_books'
    )

    # 'admin' is the approver/admin who processed the request (mapped via approved_by)
    admin = db.relationship(
        'User',
        foreign_keys=[approved_by],
        back_populates='approved_borrows'
    )

    # book relationship: assumes Book model has borrow_records = db.relationship('BorrowRecord', back_populates='book')
    book = db.relationship('Book', back_populates='borrow_records')
    
    def is_overdue(self):
        if self.status == 'borrowed' and self.due_date:
            return datetime.utcnow() > self.due_date
        return False
    
    def calculate_fine(self):
        if self.is_overdue():
            days_overdue = (datetime.utcnow() - self.due_date).days
            return days_overdue * Config.OVERDUE_FINE_PER_DAY
        return 0.0
    
    def approve(self, admin_id):
        self.status = 'borrowed'
        self.approved_by = admin_id
        self.borrow_date = datetime.utcnow()
        self.due_date = datetime.utcnow() + timedelta(days=Config.BORROW_PERIOD_DAYS)
    
    def reject(self, admin_id, reason=None):
        self.status = 'rejected'
        self.approved_by = admin_id
        if reason:
            self.admin_notes = reason
    
    def return_book(self):
        self.status = 'returned'
        self.return_date = datetime.utcnow()
        if self.is_overdue():
            self.fine_amount = self.calculate_fine()
    
    def to_dict(self):
        return {
            'id': self.id,
            'user': {
                'id': self.user.id if self.user else None,
                'username': self.user.username if self.user else None,
                'email': self.user.email if self.user else None,
                'full_name': self.user.full_name if self.user else None
            },
            'book': self.book.to_dict() if self.book else None,
            'status': self.status,
            'request_date': self.request_date.isoformat() if self.request_date else None,
            'borrow_date': self.borrow_date.isoformat() if self.borrow_date else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'return_date': self.return_date.isoformat() if self.return_date else None,
            'is_overdue': self.is_overdue(),
            'fine_amount': self.fine_amount,
            'fine_paid': self.fine_paid,
            'admin_notes': self.admin_notes
        }
    
    def __repr__(self):
        return f'<BorrowRecord {self.id} - User:{self.user_id} Book:{self.book_id}>'

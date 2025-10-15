from datetime import datetime
from app import db
from app.models import BorrowRecord, Book, User
from app.utils.email_handler import (
    send_borrow_request_notification,
    send_borrow_approval_email,
    send_borrow_rejection_email
)
from config import Config

class BorrowService:
    
    @staticmethod
    def request_borrow(user_id, book_id):
        """Create a borrow request"""
        user = User.query.get(user_id)
        book = Book.query.get(book_id)
        
        if not book:
            return None, "Book not found"
        
        if not book.is_available():
            return None, "Book is not available"
        
        # Check if user has reached maximum borrow limit
        active_borrows = BorrowRecord.query.filter_by(
            user_id=user_id,
            status='borrowed'
        ).count()
        
        if active_borrows >= Config.MAX_BOOKS_PER_USER:
            return None, f"You have reached the maximum limit of {Config.MAX_BOOKS_PER_USER} books"
        
        # Check if user already has a pending/active request for this book
        existing_request = BorrowRecord.query.filter_by(
            user_id=user_id,
            book_id=book_id
        ).filter(
            BorrowRecord.status.in_(['requested', 'borrowed'])
        ).first()
        
        if existing_request:
            return None, "You already have an active request for this book"
        
        # Check for unpaid fines
        unpaid_fines = BorrowRecord.query.filter_by(
            user_id=user_id,
            fine_paid=False
        ).filter(
            BorrowRecord.fine_amount > 0
        ).first()
        
        if unpaid_fines:
            return None, "Please clear your pending fines before borrowing more books"
        
        # Create borrow request
        borrow_record = BorrowRecord(
            user_id=user_id,
            book_id=book_id,
            status='requested'
        )
        db.session.add(borrow_record)
        db.session.commit()
        
        # Notify admin
        admin = User.query.filter_by(role='super_admin').first()
        if admin:
            send_borrow_request_notification(user, book, admin.email)
        
        return borrow_record.to_dict(), None
    
    @staticmethod
    def approve_request(record_id, admin_id):
        """Approve a borrow request"""
        record = BorrowRecord.query.get(record_id)
        
        if not record:
            return None, "Record not found"
        
        if record.status != 'requested':
            return None, "Only pending requests can be approved"
        
        book = record.book
        if not book.is_available():
            return None, "Book is no longer available"
        
        # Approve and update inventory
        record.approve(admin_id)
        book.available_copies -= 1
        
        db.session.commit()
        
        # Send approval email
        send_borrow_approval_email(record.user, book, record.due_date)
        
        return record.to_dict(), None
    
    @staticmethod
    def reject_request(record_id, admin_id, reason=None):
        """Reject a borrow request"""
        record = BorrowRecord.query.get(record_id)
        
        if not record:
            return None, "Record not found"
        
        if record.status != 'requested':
            return None, "Only pending requests can be rejected"
        
        record.reject(admin_id, reason)
        db.session.commit()
        
        # Send rejection email
        send_borrow_rejection_email(record.user, record.book, reason)
        
        return record.to_dict(), None
    
    @staticmethod
    def return_book(record_id):
        """Process book return"""
        record = BorrowRecord.query.get(record_id)
        
        if not record:
            return None, "Record not found"
        
        if record.status != 'borrowed':
            return None, "Only borrowed books can be returned"
        
        # Return book and update inventory
        record.return_book()
        book = record.book
        book.available_copies += 1
        
        db.session.commit()
        
        return record.to_dict(), None
    
    @staticmethod
    def get_user_borrows(user_id, status=None):
        """Get user's borrow records"""
        query = BorrowRecord.query.filter_by(user_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        records = query.order_by(BorrowRecord.created_at.desc()).all()
        return [record.to_dict() for record in records]
    
    @staticmethod
    def get_all_requests(status=None, page=1, per_page=20):
        """Get all borrow requests for admin"""
        query = BorrowRecord.query
        
        if status:
            query = query.filter_by(status=status)
        
        query = query.order_by(BorrowRecord.created_at.desc())
        
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return {
            'records': [record.to_dict() for record in pagination.items],
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }
    
    @staticmethod
    def get_overdue_books():
        """Get all overdue books"""
        records = BorrowRecord.query.filter_by(status='borrowed').all()
        overdue = [r for r in records if r.is_overdue()]
        return [record.to_dict() for record in overdue]
    
    @staticmethod
    def mark_fine_paid(record_id):
        """Mark fine as paid"""
        record = BorrowRecord.query.get(record_id)
        
        if not record:
            return None, "Record not found"
        
        if record.fine_amount == 0:
            return None, "No fine to pay"
        
        record.fine_paid = True
        db.session.commit()
        
        return record.to_dict(), None
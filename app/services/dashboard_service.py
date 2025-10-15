from sqlalchemy import func
from datetime import datetime, timedelta
from app import db
from app.models import Book, User, BorrowRecord, Category, UploadLog

class DashboardService:
    
    @staticmethod
    def get_admin_stats():
        """Get statistics for admin dashboard"""
        # Total counts
        total_books = Book.query.count()
        total_users = User.query.filter_by(role='user').count()
        total_categories = Category.query.count()
        
        # Borrow statistics
        total_borrowed = BorrowRecord.query.filter_by(status='borrowed').count()
        pending_requests = BorrowRecord.query.filter_by(status='requested').count()
        overdue_count = len([r for r in BorrowRecord.query.filter_by(status='borrowed').all() if r.is_overdue()])
        
        # Recent uploads
        recent_uploads = UploadLog.query.order_by(
            UploadLog.created_at.desc()
        ).limit(5).all()
        
        # Most borrowed books
        most_borrowed = db.session.query(
            Book,
            func.count(BorrowRecord.id).label('borrow_count')
        ).join(BorrowRecord).group_by(Book.id).order_by(
            func.count(BorrowRecord.id).desc()
        ).limit(10).all()
        
        # Category distribution
        category_stats = db.session.query(
            Category.name,
            func.count(Book.id).label('book_count')
        ).join(Book).group_by(Category.name).all()
        
        # Recent activity (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        recent_borrows = BorrowRecord.query.filter(
            BorrowRecord.created_at >= thirty_days_ago
        ).count()
        
        recent_users = User.query.filter(
            User.created_at >= thirty_days_ago,
            User.role == 'user'
        ).count()
        
        # Top rated books
        top_rated = Book.query.filter(
            Book.total_ratings > 0
        ).order_by(
            Book.average_rating.desc(),
            Book.total_ratings.desc()
        ).limit(10).all()
        
        return {
            'totals': {
                'books': total_books,
                'users': total_users,
                'categories': total_categories,
                'borrowed': total_borrowed,
                'pending_requests': pending_requests,
                'overdue': overdue_count
            },
            'recent_activity': {
                'borrows_30d': recent_borrows,
                'new_users_30d': recent_users
            },
            'recent_uploads': [log.to_dict() for log in recent_uploads],
            'most_borrowed': [
                {
                    'book': book.to_dict(),
                    'borrow_count': count
                }
                for book, count in most_borrowed
            ],
            'top_rated': [book.to_dict() for book in top_rated],
            'category_distribution': [
                {'category': name, 'count': count}
                for name, count in category_stats
            ]
        }
    
    @staticmethod
    def get_user_stats(user_id):
        """Get statistics for user dashboard"""
        # Current borrowed books
        currently_borrowed = BorrowRecord.query.filter_by(
            user_id=user_id,
            status='borrowed'
        ).all()
        
        # Borrow history
        total_borrowed = BorrowRecord.query.filter_by(
            user_id=user_id
        ).filter(
            BorrowRecord.status.in_(['borrowed', 'returned'])
        ).count()
        
        # Overdue books
        overdue_books = [r for r in currently_borrowed if r.is_overdue()]
        
        # Total fines
        total_fines = db.session.query(
            func.sum(BorrowRecord.fine_amount)
        ).filter_by(user_id=user_id).scalar() or 0
        
        unpaid_fines = db.session.query(
            func.sum(BorrowRecord.fine_amount)
        ).filter_by(
            user_id=user_id,
            fine_paid=False
        ).filter(
            BorrowRecord.fine_amount > 0
        ).scalar() or 0
        
        # Pending requests
        pending_requests = BorrowRecord.query.filter_by(
            user_id=user_id,
            status='requested'
        ).all()
        
        # Recent history
        recent_history = BorrowRecord.query.filter_by(
            user_id=user_id
        ).order_by(
            BorrowRecord.updated_at.desc()
        ).limit(10).all()
        
        return {
            'currently_borrowed': [r.to_dict() for r in currently_borrowed],
            'currently_borrowed_count': len(currently_borrowed),
            'total_borrowed': total_borrowed,
            'overdue_books': [r.to_dict() for r in overdue_books],
            'overdue_count': len(overdue_books),
            'pending_requests': [r.to_dict() for r in pending_requests],
            'pending_count': len(pending_requests),
            'total_fines': float(total_fines),
            'unpaid_fines': float(unpaid_fines),
            'recent_history': [r.to_dict() for r in recent_history]
        }
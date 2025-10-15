from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
from app.models import BorrowRecord
from app.utils.email_handler import send_due_date_reminder, send_overdue_notice

scheduler = BackgroundScheduler()

def check_due_dates():
    """Check for books due soon and send reminders"""
    with scheduler.app.app_context():
        # Get books due in 3 days
        three_days_later = datetime.utcnow() + timedelta(days=3)
        three_days_start = datetime.utcnow() + timedelta(days=2, hours=23)
        
        due_soon = BorrowRecord.query.filter(
            BorrowRecord.status == 'borrowed',
            BorrowRecord.due_date >= three_days_start,
            BorrowRecord.due_date <= three_days_later
        ).all()
        
        for record in due_soon:
            days_until_due = (record.due_date - datetime.utcnow()).days
            if days_until_due >= 0:
                send_due_date_reminder(
                    record.user,
                    record.book,
                    record.due_date,
                    days_until_due
                )

def check_overdue_books():
    """Check for overdue books and send notices"""
    with scheduler.app.app_context():
        borrowed = BorrowRecord.query.filter_by(status='borrowed').all()
        
        for record in borrowed:
            if record.is_overdue():
                # Update status to overdue
                if record.status != 'overdue':
                    record.status = 'overdue'
                
                # Calculate fine
                fine = record.calculate_fine()
                days_overdue = (datetime.utcnow() - record.due_date).days
                
                # Send notice every 3 days
                if days_overdue % 3 == 0:
                    send_overdue_notice(
                        record.user,
                        record.book,
                        days_overdue,
                        fine
                    )
        
        scheduler.app.extensions['sqlalchemy'].db.session.commit()

def init_scheduler(app):
    """Initialize scheduler with Flask app"""
    scheduler.app = app
    
    # Check due dates daily at 9 AM
    scheduler.add_job(
        func=check_due_dates,
        trigger='cron',
        hour=9,
        minute=0,
        id='check_due_dates'
    )
    
    # Check overdue books daily at 10 AM
    scheduler.add_job(
        func=check_overdue_books,
        trigger='cron',
        hour=10,
        minute=0,
        id='check_overdue_books'
    )
    
    scheduler.start()
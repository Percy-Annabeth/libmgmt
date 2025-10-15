from flask_mail import Message
from flask import current_app, render_template_string
from app import mail
import traceback

def send_email(to, subject, html_body, text_body=None):
    """Send email"""
    try:
        msg = Message(
            subject=subject,
            recipients=[to] if isinstance(to, str) else to,
            html=html_body,
            body=text_body or html_body
        )
        mail.send(msg)
        return True
    except Exception as e:
        current_app.logger.error(f'Error sending email: {str(e)}')
        current_app.logger.error(traceback.format_exc())
        return False

def send_welcome_email(user):
    """Send welcome email to new user"""
    subject = "Welcome to Library Management System"
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #4A90E2;">Welcome to Our Library!</h2>
                <p>Hello {user.full_name or user.username},</p>
                <p>Your account has been successfully created. You can now:</p>
                <ul>
                    <li>Search and browse our extensive book collection</li>
                    <li>Request to borrow books</li>
                    <li>Rate and review books you've read</li>
                    <li>Track your borrowing history</li>
                </ul>
                <p>Happy reading!</p>
                <p style="color: #666; font-size: 12px; margin-top: 30px;">
                    This is an automated email. Please do not reply.
                </p>
            </div>
        </body>
    </html>
    """
    return send_email(user.email, subject, html_body)

def send_borrow_request_notification(user, book, admin_email):
    """Notify admin of new borrow request"""
    subject = f"New Book Borrow Request - {book.title}"
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #4A90E2;">New Borrow Request</h2>
                <p><strong>User:</strong> {user.full_name or user.username} ({user.email})</p>
                <p><strong>Book:</strong> {book.title}</p>
                <p><strong>Author:</strong> {book.author}</p>
                <p><strong>ISBN:</strong> {book.isbn}</p>
                <p>Please review and approve/reject this request from the admin dashboard.</p>
            </div>
        </body>
    </html>
    """
    return send_email(admin_email, subject, html_body)

def send_borrow_approval_email(user, book, due_date):
    """Send email when borrow request is approved"""
    subject = f"Book Request Approved - {book.title}"
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #4CAF50;">Your Request Has Been Approved!</h2>
                <p>Hello {user.full_name or user.username},</p>
                <p>Great news! Your request to borrow <strong>"{book.title}"</strong> has been approved.</p>
                <div style="background-color: #f5f5f5; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p><strong>Book:</strong> {book.title}</p>
                    <p><strong>Author:</strong> {book.author}</p>
                    <p><strong>Due Date:</strong> {due_date.strftime('%B %d, %Y')}</p>
                </div>
                <p>Please return the book by the due date to avoid fines.</p>
                <p>Happy reading!</p>
            </div>
        </body>
    </html>
    """
    return send_email(user.email, subject, html_body)

def send_borrow_rejection_email(user, book, reason=None):
    """Send email when borrow request is rejected"""
    subject = f"Book Request Update - {book.title}"
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #FF5722;">Request Update</h2>
                <p>Hello {user.full_name or user.username},</p>
                <p>We're sorry, but your request to borrow <strong>"{book.title}"</strong> could not be approved at this time.</p>
                {f'<p><strong>Reason:</strong> {reason}</p>' if reason else ''}
                <p>You can browse other available books in our collection.</p>
            </div>
        </body>
    </html>
    """
    return send_email(user.email, subject, html_body)

def send_due_date_reminder(user, book, due_date, days_until_due):
    """Send reminder email for upcoming due date"""
    subject = f"Reminder: Book Due in {days_until_due} Days - {book.title}"
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #FF9800;">Reminder: Book Due Soon</h2>
                <p>Hello {user.full_name or user.username},</p>
                <p>This is a friendly reminder that the following book is due in <strong>{days_until_due} days</strong>:</p>
                <div style="background-color: #fff3cd; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #FF9800;">
                    <p><strong>Book:</strong> {book.title}</p>
                    <p><strong>Author:</strong> {book.author}</p>
                    <p><strong>Due Date:</strong> {due_date.strftime('%B %d, %Y')}</p>
                </div>
                <p>Please return the book on time to avoid late fees.</p>
            </div>
        </body>
    </html>
    """
    return send_email(user.email, subject, html_body)

def send_overdue_notice(user, book, days_overdue, fine_amount):
    """Send overdue notice"""
    subject = f"OVERDUE: {book.title}"
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #F44336;">Book Overdue</h2>
                <p>Hello {user.full_name or user.username},</p>
                <p>The following book is now <strong>{days_overdue} days overdue</strong>:</p>
                <div style="background-color: #ffebee; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #F44336;">
                    <p><strong>Book:</strong> {book.title}</p>
                    <p><strong>Author:</strong> {book.author}</p>
                    <p><strong>Days Overdue:</strong> {days_overdue}</p>
                    <p><strong>Current Fine:</strong> ${fine_amount:.2f}</p>
                </div>
                <p>Please return the book as soon as possible. Late fees continue to accrue daily.</p>
            </div>
        </body>
    </html>
    """
    return send_email(user.email, subject, html_body)
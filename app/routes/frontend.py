from flask import Blueprint, render_template

frontend_bp = Blueprint('frontend', __name__)

@frontend_bp.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@frontend_bp.route('/books')
def books_page():
    """Books listing page"""
    return render_template('books.html')

@frontend_bp.route('/books/<int:book_id>')
def book_detail(book_id):
    """Book detail page"""
    return render_template('book_detail.html', book_id=book_id)

@frontend_bp.route('/login')
def login_page():
    """Login page"""
    return render_template('login.html')

@frontend_bp.route('/register')
def register_page():
    """Register page"""
    return render_template('register.html')

@frontend_bp.route('/dashboard')
def dashboard():
    """Dashboard page"""
    return render_template('dashboard.html')
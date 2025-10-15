"""
Sample API tests using pytest
Install: pip install pytest pytest-flask
Run: pytest tests/
"""
import pytest
from app import create_app, db
from app.models import User, Book, Category

@pytest.fixture
def app():
    """Create application for testing"""
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()

@pytest.fixture
def admin_user(app):
    """Create admin user"""
    with app.app_context():
        admin = User(
            email='admin@test.com',
            username='admin',
            full_name='Admin User',
            role='super_admin'
        )
        admin.set_password('password123')
        db.session.add(admin)
        db.session.commit()
        return admin

@pytest.fixture
def normal_user(app):
    """Create normal user"""
    with app.app_context():
        user = User(
            email='user@test.com',
            username='testuser',
            full_name='Test User',
            role='user'
        )
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        return user

@pytest.fixture
def sample_book(app):
    """Create sample book"""
    with app.app_context():
        category = Category(name='Fiction')
        db.session.add(category)
        db.session.flush()
        
        book = Book(
            isbn='978-0-12345-678-9',
            title='Test Book',
            author='Test Author',
            category_id=category.id,
            total_copies=3,
            available_copies=3
        )
        db.session.add(book)
        db.session.commit()
        return book

def get_auth_token(client, email, password):
    """Helper to get authentication token"""
    response = client.post('/api/auth/login', json={
        'email': email,
        'password': password
    })
    return response.json['access_token']

# Auth Tests
def test_register(client):
    """Test user registration"""
    response = client.post('/api/auth/register', json={
        'email': 'newuser@test.com',
        'username': 'newuser',
        'password': 'password123',
        'full_name': 'New User'
    })
    assert response.status_code == 201
    assert 'access_token' in response.json

def test_login(client, normal_user):
    """Test user login"""
    response = client.post('/api/auth/login', json={
        'email': 'user@test.com',
        'password': 'password123'
    })
    assert response.status_code == 200
    assert 'access_token' in response.json

def test_login_invalid_credentials(client):
    """Test login with invalid credentials"""
    response = client.post('/api/auth/login', json={
        'email': 'wrong@test.com',
        'password': 'wrongpassword'
    })
    assert response.status_code == 401

# Book Tests
def test_search_books(client, sample_book):
    """Test book search"""
    response = client.get('/api/books/search?q=Test')
    assert response.status_code == 200
    assert len(response.json['books']) > 0

def test_get_book_details(client, sample_book):
    """Test get book details"""
    response = client.get(f'/api/books/{sample_book.id}')
    assert response.status_code == 200
    assert response.json['title'] == 'Test Book'

def test_create_book_admin(client, admin_user):
    """Test book creation by admin"""
    token = get_auth_token(client, 'admin@test.com', 'password123')
    
    response = client.post('/api/books/', 
        headers={'Authorization': f'Bearer {token}'},
        json={
            'isbn': '978-0-98765-432-1',
            'title': 'New Book',
            'author': 'New Author',
            'total_copies': 2
        }
    )
    assert response.status_code == 201

def test_create_book_unauthorized(client, normal_user):
    """Test book creation by normal user (should fail)"""
    token = get_auth_token(client, 'user@test.com', 'password123')
    
    response = client.post('/api/books/',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'title': 'New Book',
            'author': 'New Author'
        }
    )
    assert response.status_code == 403

# Borrow Tests
def test_request_borrow(client, normal_user, sample_book):
    """Test borrow request"""
    token = get_auth_token(client, 'user@test.com', 'password123')
    
    response = client.post('/api/borrow/request',
        headers={'Authorization': f'Bearer {token}'},
        json={'book_id': sample_book.id}
    )
    assert response.status_code == 201

def test_get_user_borrows(client, normal_user):
    """Test get user's borrow records"""
    token = get_auth_token(client, 'user@test.com', 'password123')
    
    response = client.get('/api/borrow/my-borrows',
        headers={'Authorization': f'Bearer {token}'}
    )
    assert response.status_code == 200

# Dashboard Tests
def test_user_dashboard(client, normal_user):
    """Test user dashboard"""
    token = get_auth_token(client, 'user@test.com', 'password123')
    
    response = client.get('/api/dashboard/user',
        headers={'Authorization': f'Bearer {token}'}
    )
    assert response.status_code == 200
    assert 'currently_borrowed' in response.json

def test_admin_dashboard(client, admin_user):
    """Test admin dashboard"""
    token = get_auth_token(client, 'admin@test.com', 'password123')
    
    response = client.get('/api/admin/dashboard',
        headers={'Authorization': f'Bearer {token}'}
    )
    assert response.status_code == 200
    assert 'totals' in response.json
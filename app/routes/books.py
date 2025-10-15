from flask import Blueprint, request, jsonify
from app import db
from app.models import Book, Category
from app.auth.jwt_handler import token_required, admin_required
from app.services.book_service import BookService

books_bp = Blueprint('books', __name__, url_prefix='/api/books')

@books_bp.route('/search', methods=['GET'])
def search_books():
    """Search books with filters"""
    query = request.args.get('q', '')
    category_id = request.args.get('category_id', type=int)
    author = request.args.get('author', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    result = BookService.search_books(query, category_id, author, page, per_page)
    return jsonify(result), 200

@books_bp.route('/autocomplete', methods=['GET'])
def autocomplete():
    """Autocomplete search"""
    query = request.args.get('q', '')
    results = BookService.autocomplete_search(query)
    return jsonify({'results': results}), 200

@books_bp.route('/<int:book_id>', methods=['GET'])
def get_book(book_id):
    """Get book details"""
    book = BookService.get_book_details(book_id)
    if not book:
        return jsonify({'message': 'Book not found'}), 404
    return jsonify(book), 200

@books_bp.route('/', methods=['POST'])
@admin_required
def create_book(current_user):
    """Create new book (Admin only)"""
    data = request.get_json()
    
    title = data.get('title', '').strip()
    author = data.get('author', '').strip()
    
    if not title or not author:
        return jsonify({'message': 'Title and author are required'}), 400
    
    # Check if ISBN exists
    isbn = data.get('isbn')
    if isbn and Book.query.filter_by(isbn=isbn).first():
        return jsonify({'message': 'Book with this ISBN already exists'}), 400
    
    book = Book(
        isbn=isbn,
        title=title,
        author=author,
        publisher=data.get('publisher'),
        publication_year=data.get('publication_year'),
        category_id=data.get('category_id'),
        description=data.get('description'),
        cover_image=data.get('cover_image'),
        total_copies=data.get('total_copies', 1),
        available_copies=data.get('total_copies', 1)
    )
    
    db.session.add(book)
    db.session.commit()
    
    return jsonify({
        'message': 'Book created successfully',
        'book': book.to_dict()
    }), 201

@books_bp.route('/<int:book_id>', methods=['PUT'])
@admin_required
def update_book(current_user, book_id):
    """Update book (Admin only)"""
    book = Book.query.get(book_id)
    if not book:
        return jsonify({'message': 'Book not found'}), 404
    
    data = request.get_json()
    
    if 'title' in data:
        book.title = data['title'].strip()
    if 'author' in data:
        book.author = data['author'].strip()
    if 'isbn' in data:
        isbn = data['isbn']
        existing = Book.query.filter_by(isbn=isbn).first()
        if existing and existing.id != book_id:
            return jsonify({'message': 'ISBN already in use'}), 400
        book.isbn = isbn
    if 'publisher' in data:
        book.publisher = data['publisher']
    if 'publication_year' in data:
        book.publication_year = data['publication_year']
    if 'category_id' in data:
        book.category_id = data['category_id']
    if 'description' in data:
        book.description = data['description']
    if 'cover_image' in data:
        book.cover_image = data['cover_image']
    if 'total_copies' in data:
        diff = data['total_copies'] - book.total_copies
        book.total_copies = data['total_copies']
        book.available_copies += diff
    
    db.session.commit()
    
    return jsonify({
        'message': 'Book updated successfully',
        'book': book.to_dict()
    }), 200

@books_bp.route('/<int:book_id>', methods=['DELETE'])
@admin_required
def delete_book(current_user, book_id):
    """Delete book (Admin only)"""
    book = Book.query.get(book_id)
    if not book:
        return jsonify({'message': 'Book not found'}), 404
    
    # Check if book has active borrows
    from app.models import BorrowRecord
    active_borrows = BorrowRecord.query.filter_by(
        book_id=book_id,
        status='borrowed'
    ).first()
    
    if active_borrows:
        return jsonify({'message': 'Cannot delete book with active borrows'}), 400
    
    db.session.delete(book)
    db.session.commit()
    
    return jsonify({'message': 'Book deleted successfully'}), 200

@books_bp.route('/<int:book_id>/reviews', methods=['POST'])
@token_required
def add_review(current_user, book_id):
    """Add or update book review"""
    data = request.get_json()
    
    rating = data.get('rating')
    comment = data.get('comment', '').strip()
    
    if not rating or rating < 1 or rating > 5:
        return jsonify({'message': 'Rating must be between 1 and 5'}), 400
    
    review, error = BookService.add_review(current_user.id, book_id, rating, comment)
    
    if error:
        return jsonify({'message': error}), 400
    
    return jsonify({
        'message': 'Review submitted successfully',
        'review': review
    }), 201

@books_bp.route('/recommendations', methods=['GET'])
@token_required
def get_recommendations(current_user):
    """Get personalized book recommendations"""
    limit = request.args.get('limit', 10, type=int)
    recommendations = BookService.get_recommendations(current_user.id, limit)
    return jsonify({'recommendations': recommendations}), 200

@books_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get all categories"""
    categories = Category.query.all()
    return jsonify({
        'categories': [cat.to_dict() for cat in categories]
    }), 200

@books_bp.route('/categories', methods=['POST'])
@admin_required
def create_category(current_user):
    """Create new category (Admin only)"""
    data = request.get_json()
    
    name = data.get('name', '').strip()
    if not name:
        return jsonify({'message': 'Category name is required'}), 400
    
    if Category.query.filter_by(name=name).first():
        return jsonify({'message': 'Category already exists'}), 400
    
    category = Category(
        name=name,
        description=data.get('description', '').strip()
    )
    
    db.session.add(category)
    db.session.commit()
    
    return jsonify({
        'message': 'Category created successfully',
        'category': category.to_dict()
    }), 201
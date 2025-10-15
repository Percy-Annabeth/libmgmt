from datetime import datetime
from app import db

class Category(db.Model):
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    books = db.relationship('Book', back_populates='category', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'book_count': self.books.count()
        }
    
    def __repr__(self):
        return f'<Category {self.name}>'


class Book(db.Model):
    __tablename__ = 'books'
    
    id = db.Column(db.Integer, primary_key=True)
    isbn = db.Column(db.String(20), unique=True, index=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    author = db.Column(db.String(150), nullable=False)
    publisher = db.Column(db.String(150))
    publication_year = db.Column(db.Integer)
    
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    category = db.relationship('Category', back_populates='books')
    
    description = db.Column(db.Text)
    cover_image = db.Column(db.String(255))
    
    # Inventory
    total_copies = db.Column(db.Integer, default=1)
    available_copies = db.Column(db.Integer, default=1)
    
    # Ratings
    average_rating = db.Column(db.Float, default=0.0)
    total_ratings = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    borrow_records = db.relationship('BorrowRecord', back_populates='book', lazy='dynamic')
    reviews = db.relationship('Review', back_populates='book', lazy='dynamic')
    
    def is_available(self):
        return self.available_copies > 0
    
    def to_dict(self, include_reviews=False):
        data = {
            'id': self.id,
            'isbn': self.isbn,
            'title': self.title,
            'author': self.author,
            'publisher': self.publisher,
            'publication_year': self.publication_year,
            'category': self.category.to_dict() if self.category else None,
            'description': self.description,
            'cover_image': self.cover_image,
            'total_copies': self.total_copies,
            'available_copies': self.available_copies,
            'is_available': self.is_available(),
            'average_rating': round(self.average_rating, 2),
            'total_ratings': self.total_ratings,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        
        if include_reviews:
            data['reviews'] = [r.to_dict() for r in self.reviews.order_by(Review.created_at.desc()).limit(10)]
        
        return data
    
    def __repr__(self):
        return f'<Book {self.title}>'


class Review(db.Model):
    __tablename__ = 'reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    
    rating = db.Column(db.Integer, nullable=False)  # 1-5
    comment = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = db.relationship('User', back_populates='reviews')
    book = db.relationship('Book', back_populates='reviews')
    
    __table_args__ = (
        db.UniqueConstraint('user_id', 'book_id', name='unique_user_book_review'),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'user': {
                'id': self.user.id,
                'username': self.user.username,
                'full_name': self.user.full_name
            },
            'rating': self.rating,
            'comment': self.comment,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Review {self.id} - Book:{self.book_id} User:{self.user_id}>'
from sqlalchemy import or_, func
from app import db
from app.models import Book, Category, Review, BorrowRecord

class BookService:
    
    @staticmethod
    def search_books(query, category_id=None, author=None, page=1, per_page=20):
        """Search books with filters"""
        books_query = Book.query
        
        # Search in title, author, ISBN
        if query:
            search_term = f"%{query}%"
            books_query = books_query.filter(
                or_(
                    Book.title.ilike(search_term),
                    Book.author.ilike(search_term),
                    Book.isbn.ilike(search_term)
                )
            )
        
        # Filter by category
        if category_id:
            books_query = books_query.filter_by(category_id=category_id)
        
        # Filter by author
        if author:
            books_query = books_query.filter(Book.author.ilike(f"%{author}%"))
        
        # Order by relevance and rating
        books_query = books_query.order_by(Book.average_rating.desc(), Book.title)
        
        # Paginate
        pagination = books_query.paginate(page=page, per_page=per_page, error_out=False)
        
        return {
            'books': [book.to_dict() for book in pagination.items],
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page,
            'per_page': per_page
        }
    
    @staticmethod
    def get_book_details(book_id):
        """Get detailed book information"""
        book = Book.query.get(book_id)
        if not book:
            return None
        return book.to_dict(include_reviews=True)
    
    @staticmethod
    def get_recommendations(user_id, limit=10):
        """Get book recommendations for user"""
        # Get books from categories user has borrowed from
        borrowed_categories = db.session.query(Book.category_id).join(
            BorrowRecord
        ).filter(
            BorrowRecord.user_id == user_id,
            Book.category_id.isnot(None)
        ).distinct().all()
        
        category_ids = [cat[0] for cat in borrowed_categories]
        
        if category_ids:
            # Recommend highly rated books from same categories
            recommended = Book.query.filter(
                Book.category_id.in_(category_ids),
                Book.available_copies > 0
            ).order_by(
                Book.average_rating.desc()
            ).limit(limit).all()
        else:
            # Recommend popular books
            recommended = Book.query.filter(
                Book.available_copies > 0
            ).order_by(
                Book.total_ratings.desc(),
                Book.average_rating.desc()
            ).limit(limit).all()
        
        return [book.to_dict() for book in recommended]
    
    @staticmethod
    def add_review(user_id, book_id, rating, comment=None):
        """Add or update book review"""
        # Check if user has borrowed this book
        has_borrowed = BorrowRecord.query.filter_by(
            user_id=user_id,
            book_id=book_id,
            status='returned'
        ).first()
        
        if not has_borrowed:
            return None, "You can only review books you have borrowed and returned"
        
        # Check if review exists
        review = Review.query.filter_by(user_id=user_id, book_id=book_id).first()
        
        if review:
            # Update existing review
            old_rating = review.rating
            review.rating = rating
            review.comment = comment
        else:
            # Create new review
            review = Review(
                user_id=user_id,
                book_id=book_id,
                rating=rating,
                comment=comment
            )
            db.session.add(review)
            old_rating = None
        
        db.session.flush()
        
        # Update book's average rating
        book = Book.query.get(book_id)
        if old_rating is None:
            # New review
            total = book.total_ratings
            avg = book.average_rating
            book.total_ratings += 1
            book.average_rating = ((avg * total) + rating) / book.total_ratings
        else:
            # Updated review
            total = book.total_ratings
            avg = book.average_rating
            book.average_rating = ((avg * total) - old_rating + rating) / total
        
        db.session.commit()
        
        return review.to_dict(), None
    
    @staticmethod
    def autocomplete_search(query, limit=10):
        """Autocomplete search for books"""
        if not query or len(query) < 2:
            return []
        
        search_term = f"{query}%"
        books = Book.query.filter(
            or_(
                Book.title.ilike(search_term),
                Book.author.ilike(search_term)
            )
        ).limit(limit).all()
        
        results = []
        for book in books:
            results.append({
                'id': book.id,
                'title': book.title,
                'author': book.author,
                'type': 'book'
            })
        
        return results
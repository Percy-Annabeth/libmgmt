"""
Seed the database with sample data
Run: python seed_database.py
"""
from app import create_app, db
from app.models import Book, Category, User

def seed_database():
    app = create_app()
    
    with app.app_context():
        print("🌱 Seeding database...")
        
        # Create categories
        categories_data = [
            {'name': 'Fantasy', 'description': 'Fantasy and magical worlds'},
            {'name': 'Fiction', 'description': 'General fiction novels'},
            {'name': 'Science Fiction', 'description': 'Science fiction and futuristic stories'},
            {'name': 'Romance', 'description': 'Romantic novels'},
            {'name': 'Science', 'description': 'Scientific and educational books'},
        ]
        
        categories = {}
        for cat_data in categories_data:
            category = Category.query.filter_by(name=cat_data['name']).first()
            if not category:
                category = Category(**cat_data)
                db.session.add(category)
                db.session.flush()
            categories[cat_data['name']] = category
            print(f"✓ Category: {cat_data['name']}")
        
        db.session.commit()
        
        # Create books
        books_data = [
            {
                'isbn': '978-0-7475-3269-9',
                'title': 'Harry Potter and the Philosopher\'s Stone',
                'author': 'J.K. Rowling',
                'publisher': 'Bloomsbury',
                'publication_year': 1997,
                'category': 'Fantasy',
                'total_copies': 5,
                'available_copies': 5,
                'description': 'First book in the Harry Potter series'
            },
            {
                'isbn': '978-0-06-112008-4',
                'title': 'To Kill a Mockingbird',
                'author': 'Harper Lee',
                'publisher': 'J.B. Lippincott & Co.',
                'publication_year': 1960,
                'category': 'Fiction',
                'total_copies': 3,
                'available_copies': 3,
                'description': 'Classic American novel about racial injustice'
            },
            {
                'isbn': '978-0-452-28423-4',
                'title': '1984',
                'author': 'George Orwell',
                'publisher': 'Secker & Warburg',
                'publication_year': 1949,
                'category': 'Science Fiction',
                'total_copies': 4,
                'available_copies': 4,
                'description': 'Dystopian social science fiction novel'
            },
            {
                'isbn': '978-0-7432-7356-5',
                'title': 'The Great Gatsby',
                'author': 'F. Scott Fitzgerald',
                'publisher': 'Charles Scribner\'s Sons',
                'publication_year': 1925,
                'category': 'Fiction',
                'total_copies': 3,
                'available_copies': 3,
                'description': 'Novel about the American Dream in the Jazz Age'
            },
            {
                'isbn': '978-0-316-76948-0',
                'title': 'The Catcher in the Rye',
                'author': 'J.D. Salinger',
                'publisher': 'Little, Brown and Company',
                'publication_year': 1951,
                'category': 'Fiction',
                'total_copies': 2,
                'available_copies': 2,
                'description': 'Story about teenage rebellion and alienation'
            },
            {
                'isbn': '978-0-14-017739-8',
                'title': 'Pride and Prejudice',
                'author': 'Jane Austen',
                'publisher': 'T. Egerton',
                'publication_year': 1813,
                'category': 'Romance',
                'total_copies': 4,
                'available_copies': 4,
                'description': 'Classic romance novel'
            },
            {
                'isbn': '978-0-679-78003-0',
                'title': 'The Hobbit',
                'author': 'J.R.R. Tolkien',
                'publisher': 'George Allen & Unwin',
                'publication_year': 1937,
                'category': 'Fantasy',
                'total_copies': 5,
                'available_copies': 5,
                'description': 'Fantasy novel and prelude to The Lord of the Rings'
            },
            {
                'isbn': '978-0-14-303943-3',
                'title': 'The Alchemist',
                'author': 'Paulo Coelho',
                'publisher': 'HarperTorch',
                'publication_year': 1988,
                'category': 'Fiction',
                'total_copies': 3,
                'available_copies': 3,
                'description': 'Philosophical novel about following your dreams'
            },
            {
                'isbn': '978-0-553-21311-7',
                'title': 'A Brief History of Time',
                'author': 'Stephen Hawking',
                'publisher': 'Bantam Dell Publishing Group',
                'publication_year': 1988,
                'category': 'Science',
                'total_copies': 2,
                'available_copies': 2,
                'description': 'Popular science book on cosmology'
            },
            {
                'isbn': '978-0-345-39180-3',
                'title': 'Dune',
                'author': 'Frank Herbert',
                'publisher': 'Chilton Books',
                'publication_year': 1965,
                'category': 'Science Fiction',
                'total_copies': 4,
                'available_copies': 4,
                'description': 'Science fiction novel set on the desert planet Arrakis'
            }
        ]
        
        for book_data in books_data:
            # Check if book already exists
            existing_book = Book.query.filter_by(isbn=book_data['isbn']).first()
            if existing_book:
                print(f"⊘ Book already exists: {book_data['title']}")
                continue
            
            category_name = book_data.pop('category')
            book = Book(
                **book_data,
                category_id=categories[category_name].id if category_name in categories else None
            )
            db.session.add(book)
            print(f"✓ Added book: {book.title}")
        
        db.session.commit()
        
        # Verify admin user exists
        admin = User.query.filter_by(email='admin@library.com').first()
        if admin:
            print(f"\n✓ Admin user exists: {admin.email}")
        else:
            print("\n⚠ Warning: Admin user not found!")
        
        # Print statistics
        total_books = Book.query.count()
        total_categories = Category.query.count()
        total_users = User.query.count()
        
        print("\n" + "="*50)
        print("📊 Database Statistics:")
        print(f"   Books: {total_books}")
        print(f"   Categories: {total_categories}")
        print(f"   Users: {total_users}")
        print("="*50)
        print("\n✅ Database seeding complete!")
        print("\n🌐 You can now browse books at: http://127.0.0.1:5000")
        print("🔐 Admin login: admin@library.com / admin123\n")

if __name__ == '__main__':
    seed_database()
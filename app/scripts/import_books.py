import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import db, create_app
from app.models.book import Book, Category
import pandas as pd

app = create_app()
app.app_context().push()  # push app context to use db

df = pd.read_excel("sample_data/books_sample.xlsx", engine="openpyxl")

for _, row in df.iterrows():
    category = Category.query.filter_by(name=row['Category']).first()
    if not category:
        category = Category(name=row['Category'])
        db.session.add(category)
        db.session.commit()

    book = Book.query.filter_by(isbn=row['ISBN']).first()
    if not book:
        book = Book(
            isbn=row['ISBN'],
            title=row['Title'],
            author=row['Author'],
            publisher=row['Publisher'],
            publication_year=row['Year'],
            category=category,
            description=row['Description'],
            total_copies=row['Total_Copies'],
            available_copies=row['Total_Copies']
        )
        db.session.add(book)

db.session.commit()
print("Books imported successfully!")

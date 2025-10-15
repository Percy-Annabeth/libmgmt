import pandas as pd
from openpyxl import Workbook
from io import BytesIO
from datetime import datetime
from app import db
from app.models import Book, User, Category, BorrowRecord, UploadLog

class ExcelHandler:
    
    @staticmethod
    def process_books_upload(file_path, uploaded_by):
        """Process books Excel upload"""
        upload_log = UploadLog(
            uploaded_by=uploaded_by,
            file_name=file_path.split('/')[-1],
            file_type='books',
            status='processing'
        )
        db.session.add(upload_log)
        db.session.commit()
        
        try:
            df = pd.read_excel(file_path)
            
            # Expected columns: ISBN, Title, Author, Publisher, Year, Category, Total_Copies, Description
            required_cols = ['Title', 'Author']
            missing_cols = [col for col in required_cols if col not in df.columns]
            
            if missing_cols:
                upload_log.status = 'failed'
                upload_log.error_message = f"Missing required columns: {', '.join(missing_cols)}"
                db.session.commit()
                return upload_log
            
            records_processed = 0
            records_success = 0
            records_failed = 0
            error_details = []
            
            for idx, row in df.iterrows():
                records_processed += 1
                try:
                    # Clean data
                    title = str(row['Title']).strip()
                    author = str(row['Author']).strip()
                    
                    if not title or not author or title == 'nan' or author == 'nan':
                        raise ValueError("Title and Author are required")
                    
                    # Get or create category
                    category = None
                    if 'Category' in row and pd.notna(row['Category']):
                        category_name = str(row['Category']).strip()
                        category = Category.query.filter_by(name=category_name).first()
                        if not category:
                            category = Category(name=category_name)
                            db.session.add(category)
                            db.session.flush()
                    
                    # Check if book exists by ISBN
                    isbn = str(row['ISBN']).strip() if 'ISBN' in row and pd.notna(row['ISBN']) else None
                    book = None
                    if isbn:
                        book = Book.query.filter_by(isbn=isbn).first()
                    
                    if book:
                        # Update existing book
                        book.title = title
                        book.author = author
                        if 'Publisher' in row and pd.notna(row['Publisher']):
                            book.publisher = str(row['Publisher']).strip()
                        if 'Year' in row and pd.notna(row['Year']):
                            book.publication_year = int(row['Year'])
                        if category:
                            book.category_id = category.id
                        if 'Total_Copies' in row and pd.notna(row['Total_Copies']):
                            total = int(row['Total_Copies'])
                            diff = total - book.total_copies
                            book.total_copies = total
                            book.available_copies += diff
                        if 'Description' in row and pd.notna(row['Description']):
                            book.description = str(row['Description']).strip()
                    else:
                        # Create new book
                        book = Book(
                            isbn=isbn,
                            title=title,
                            author=author,
                            publisher=str(row['Publisher']).strip() if 'Publisher' in row and pd.notna(row['Publisher']) else None,
                            publication_year=int(row['Year']) if 'Year' in row and pd.notna(row['Year']) else None,
                            category_id=category.id if category else None,
                            description=str(row['Description']).strip() if 'Description' in row and pd.notna(row['Description']) else None,
                            total_copies=int(row['Total_Copies']) if 'Total_Copies' in row and pd.notna(row['Total_Copies']) else 1,
                            available_copies=int(row['Total_Copies']) if 'Total_Copies' in row and pd.notna(row['Total_Copies']) else 1
                        )
                        db.session.add(book)
                    
                    records_success += 1
                    
                except Exception as e:
                    records_failed += 1
                    error_details.append({
                        'row': idx + 2,  # Excel row (1-indexed + header)
                        'error': str(e)
                    })
            
            db.session.commit()
            
            upload_log.status = 'success' if records_failed == 0 else 'failed'
            upload_log.records_processed = records_processed
            upload_log.records_success = records_success
            upload_log.records_failed = records_failed
            upload_log.error_details = error_details if error_details else None
            upload_log.completed_at = datetime.utcnow()
            db.session.commit()
            
        except Exception as e:
            upload_log.status = 'failed'
            upload_log.error_message = str(e)
            upload_log.completed_at = datetime.utcnow()
            db.session.commit()
        
        return upload_log
    
    @staticmethod
    def process_users_upload(file_path, uploaded_by):
        """Process users Excel upload"""
        upload_log = UploadLog(
            uploaded_by=uploaded_by,
            file_name=file_path.split('/')[-1],
            file_type='users',
            status='processing'
        )
        db.session.add(upload_log)
        db.session.commit()
        
        try:
            df = pd.read_excel(file_path)
            
            # Expected columns: Email, Username, Full_Name, Phone, Address, Role
            required_cols = ['Email', 'Username']
            missing_cols = [col for col in required_cols if col not in df.columns]
            
            if missing_cols:
                upload_log.status = 'failed'
                upload_log.error_message = f"Missing required columns: {', '.join(missing_cols)}"
                db.session.commit()
                return upload_log
            
            records_processed = 0
            records_success = 0
            records_failed = 0
            error_details = []
            
            for idx, row in df.iterrows():
                records_processed += 1
                try:
                    email = str(row['Email']).strip().lower()
                    username = str(row['Username']).strip()
                    
                    if not email or not username or email == 'nan' or username == 'nan':
                        raise ValueError("Email and Username are required")
                    
                    # Check if user exists
                    user = User.query.filter_by(email=email).first()
                    
                    if user:
                        # Update existing user
                        user.username = username
                        if 'Full_Name' in row and pd.notna(row['Full_Name']):
                            user.full_name = str(row['Full_Name']).strip()
                        if 'Phone' in row and pd.notna(row['Phone']):
                            user.phone = str(row['Phone']).strip()
                        if 'Address' in row and pd.notna(row['Address']):
                            user.address = str(row['Address']).strip()
                        if 'Role' in row and pd.notna(row['Role']):
                            role = str(row['Role']).strip().lower()
                            if role in ['super_admin', 'user']:
                                user.role = role
                    else:
                        # Create new user (without password, must use OAuth or reset)
                        user = User(
                            email=email,
                            username=username,
                            full_name=str(row['Full_Name']).strip() if 'Full_Name' in row and pd.notna(row['Full_Name']) else None,
                            phone=str(row['Phone']).strip() if 'Phone' in row and pd.notna(row['Phone']) else None,
                            address=str(row['Address']).strip() if 'Address' in row and pd.notna(row['Address']) else None,
                            role='user'
                        )
                        if 'Role' in row and pd.notna(row['Role']):
                            role = str(row['Role']).strip().lower()
                            if role in ['super_admin', 'user']:
                                user.role = role
                        
                        db.session.add(user)
                    
                    records_success += 1
                    
                except Exception as e:
                    records_failed += 1
                    error_details.append({
                        'row': idx + 2,
                        'error': str(e)
                    })
            
            db.session.commit()
            
            upload_log.status = 'success' if records_failed == 0 else 'failed'
            upload_log.records_processed = records_processed
            upload_log.records_success = records_success
            upload_log.records_failed = records_failed
            upload_log.error_details = error_details if error_details else None
            upload_log.completed_at = datetime.utcnow()
            db.session.commit()
            
        except Exception as e:
            upload_log.status = 'failed'
            upload_log.error_message = str(e)
            upload_log.completed_at = datetime.utcnow()
            db.session.commit()
        
        return upload_log
    
    @staticmethod
    def export_books():
        """Export all books to Excel"""
        books = Book.query.all()
        
        data = []
        for book in books:
            data.append({
                'ID': book.id,
                'ISBN': book.isbn,
                'Title': book.title,
                'Author': book.author,
                'Publisher': book.publisher,
                'Year': book.publication_year,
                'Category': book.category.name if book.category else '',
                'Total_Copies': book.total_copies,
                'Available_Copies': book.available_copies,
                'Average_Rating': round(book.average_rating, 2),
                'Total_Ratings': book.total_ratings,
                'Description': book.description
            })
        
        df = pd.DataFrame(data)
        
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Books')
        
        output.seek(0)
        return output
    
    @staticmethod
    def export_users():
        """Export all users to Excel"""
        users = User.query.all()
        
        data = []
        for user in users:
            data.append({
                'ID': user.id,
                'Email': user.email,
                'Username': user.username,
                'Full_Name': user.full_name,
                'Role': user.role,
                'Phone': user.phone,
                'Address': user.address,
                'OAuth_Provider': user.oauth_provider,
                'Active': user.is_active,
                'Created_At': user.created_at.strftime('%Y-%m-%d %H:%M:%S') if user.created_at else ''
            })
        
        df = pd.DataFrame(data)
        
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Users')
        
        output.seek(0)
        return output
    
    @staticmethod
    def export_borrow_records(status=None, start_date=None, end_date=None):
        """Export borrow records to Excel"""
        query = BorrowRecord.query
        
        if status:
            query = query.filter_by(status=status)
        if start_date:
            query = query.filter(BorrowRecord.request_date >= start_date)
        if end_date:
            query = query.filter(BorrowRecord.request_date <= end_date)
        
        records = query.all()
        
        data = []
        for record in records:
            data.append({
                'ID': record.id,
                'User_Email': record.user.email,
                'User_Name': record.user.full_name or record.user.username,
                'Book_Title': record.book.title,
                'Book_Author': record.book.author,
                'Status': record.status,
                'Request_Date': record.request_date.strftime('%Y-%m-%d %H:%M:%S') if record.request_date else '',
                'Borrow_Date': record.borrow_date.strftime('%Y-%m-%d %H:%M:%S') if record.borrow_date else '',
                'Due_Date': record.due_date.strftime('%Y-%m-%d %H:%M:%S') if record.due_date else '',
                'Return_Date': record.return_date.strftime('%Y-%m-%d %H:%M:%S') if record.return_date else '',
                'Is_Overdue': record.is_overdue(),
                'Fine_Amount': record.fine_amount,
                'Fine_Paid': record.fine_paid
            })
        
        df = pd.DataFrame(data)
        
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Borrow_Records')
        
        output.seek(0)
        return output
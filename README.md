# Library Management System

A comprehensive library management system built with Flask, featuring user authentication, book management, borrowing system, and admin dashboard.

## Features

### User Roles
- **Super Admin**: Full system access, manage books/users, approve borrow requests
- **Normal User**: Search books, borrow books, rate and review books

### Core Features
✅ User authentication (Email/Password, Google OAuth, GitHub OAuth)  
✅ Book management (CRUD operations)  
✅ Category management  
✅ Borrow/Return system with approval workflow  
✅ Book search with filters and autocomplete  
✅ Book ratings and reviews  
✅ Personalized book recommendations  
✅ Admin and User dashboards  
✅ Excel import/export for books and users  
✅ Email notifications (welcome, borrow approval/rejection, due date reminders, overdue notices)  
✅ Automated scheduler for reminders and overdue checks  
✅ Fine calculation for overdue books  

## Tech Stack

- **Backend**: Flask (Python)
- **Database**: SQLite (development) / PostgreSQL (production)
- **Authentication**: JWT, Google OAuth, GitHub OAuth
- **Excel Processing**: pandas, openpyxl
- **Email**: Flask-Mail
- **Scheduler**: APScheduler
- **API**: RESTful API

## Project Structure

```
library_mgmt/
├── app/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── book.py
│   │   ├── borrow.py
│   │   └── upload_log.py
│   ├── routes/
│   │   ├── auth.py
│   │   ├── books.py
│   │   ├── borrow.py
│   │   ├── admin.py
│   │   └── dashboard.py
│   ├── services/
│   │   ├── book_service.py
│   │   ├── borrow_service.py
│   │   └── dashboard_service.py
│   ├── utils/
│   │   ├── excel_handler.py
│   │   ├── email_handler.py
│   │   └── scheduler.py
│   ├── auth/
│   │   ├── jwt_handler.py
│   │   └── oauth.py
│   └── __init__.py
├── uploads/
├── static/
├── main.py
├── config.py
├── requirements.txt
├── .env.example
└── README.md
```

## Installation

### 1. Clone the repository
```bash
git clone <repository-url>
cd library_mgmt
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
# Edit .env with your configuration
```

### 5. Run the application
```bash
python main.py
```

The API will be available at `http://localhost:5000`

## Default Admin Credentials

```
Email: admin@library.com
Password: admin123
```

⚠️ **Important**: Change these credentials immediately in production!

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login with email/password
- `GET /api/auth/google` - Google OAuth login
- `GET /api/auth/github` - GitHub OAuth login
- `GET /api/auth/me` - Get current user

### Books
- `GET /api/books/search` - Search books
- `GET /api/books/autocomplete` - Autocomplete search
- `GET /api/books/<id>` - Get book details
- `POST /api/books` - Create book (Admin)
- `PUT /api/books/<id>` - Update book (Admin)
- `DELETE /api/books/<id>` - Delete book (Admin)
- `POST /api/books/<id>/reviews` - Add review
- `GET /api/books/recommendations` - Get recommendations
- `GET /api/books/categories` - Get all categories
- `POST /api/books/categories` - Create category (Admin)

### Borrow
- `POST /api/borrow/request` - Request to borrow
- `GET /api/borrow/my-borrows` - Get user's borrows
- `POST /api/borrow/return/<id>` - Return book
- `GET /api/borrow/requests` - Get all requests (Admin)
- `POST /api/borrow/approve/<id>` - Approve request (Admin)
- `POST /api/borrow/reject/<id>` - Reject request (Admin)
- `GET /api/borrow/overdue` - Get overdue books (Admin)
- `POST /api/borrow/fine-paid/<id>` - Mark fine as paid (Admin)

### Admin
- `GET /api/admin/dashboard` - Get admin statistics
- `POST /api/admin/upload/books` - Upload books Excel
- `POST /api/admin/upload/users` - Upload users Excel
- `GET /api/admin/upload-logs` - Get upload logs
- `GET /api/admin/export/books` - Export books to Excel
- `GET /api/admin/export/users` - Export users to Excel
- `GET /api/admin/export/borrow-records` - Export borrow records
- `GET /api/admin/users` - Get all users
- `PUT /api/admin/users/<id>` - Update user
- `DELETE /api/admin/users/<id>` - Delete user

### Dashboard
- `GET /api/dashboard/user` - Get user dashboard

## Excel Import Format

### Books Import (books.xlsx)
| ISBN | Title | Author | Publisher | Year | Category | Total_Copies | Description |
|------|-------|--------|-----------|------|----------|--------------|-------------|
| 978-0... | Book Title | Author Name | Publisher | 2024 | Fiction | 5 | Book description |

### Users Import (users.xlsx)
| Email | Username | Full_Name | Phone | Address | Role |
|-------|----------|-----------|-------|---------|------|
| user@example.com | username | Full Name | 1234567890 | Address | user |

## Email Notifications

The system sends automated emails for:
- Welcome email for new users
- Borrow request notifications to admins
- Borrow approval/rejection notifications
- Due date reminders (3 days before)
- Overdue notices (every 3 days)

## Scheduler Tasks

- **Daily at 9 AM**: Check for books due in 3 days and send reminders
- **Daily at 10 AM**: Check for overdue books and send notices

## Configuration

### Database
- Development: SQLite (`sqlite:///library.db`)
- Production: PostgreSQL (`postgresql://user:password@localhost/library_db`)

### OAuth Setup

#### Google OAuth
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Google+ API
4. Create OAuth credentials
5. Add authorized redirect URI: `http://localhost:5000/api/auth/google/callback`
6. Add credentials to `.env`

#### GitHub OAuth
1. Go to [GitHub Settings > Developer settings](https://github.com/settings/developers)
2. Create new OAuth App
3. Authorization callback URL: `http://localhost:5000/api/auth/github/callback`
4. Add credentials to `.env`

### Email Configuration
For Gmail:
1. Enable 2-Step Verification
2. Generate App Password
3. Use app password in `.env`

## Development

```bash
# Run in debug mode
python main.py

# Run tests (if implemented)
pytest

# Format code
black .

# Lint code
flake8 .
```

## Production Deployment

### Using Gunicorn
```bash
gunicorn -w 4 -b 0.0.0.0:5000 main:app
```

### Using Docker (example)
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "main:app"]
```

## Security Considerations

1. Change default admin credentials
2. Use strong SECRET_KEY and JWT_SECRET_KEY
3. Enable HTTPS in production
4. Configure CORS properly
5. Use environment variables for sensitive data
6. Regular security updates
7. Implement rate limiting
8. Add input validation and sanitization

## Future Enhancements

- QR code generation for books
- Mobile app integration
- Advanced analytics dashboard
- Book reservation system
- Multi-library support
- Reading lists and wishlists
- Social features (share reviews)
- Payment gateway for fines
- Book recommendations using ML

## License

MIT License

## Support

For issues and questions, please open an issue on GitHub.
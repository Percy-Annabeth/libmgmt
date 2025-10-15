#!/bin/bash

# Library Management System Setup Script

echo "=== Library Management System Setup ==="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo ""
echo "Creating necessary directories..."
mkdir -p uploads
mkdir -p sample_data
mkdir -p tests
mkdir -p postman

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo "Please edit .env file with your configuration"
else
    echo ""
    echo ".env file already exists"
fi

# Initialize database
echo ""
echo "Initializing database..."
python3 << EOF
from app import create_app, db
app = create_app()
with app.app_context():
    db.create_all()
    print("Database initialized successfully!")
EOF

echo ""
echo "=== Setup Complete! ==="
echo ""
echo "To start the application:"
echo "  1. Edit .env file with your configuration"
echo "  2. Activate virtual environment: source venv/bin/activate"
echo "  3. Run the application: python main.py"
echo ""
echo "Default admin credentials:"
echo "  Email: admin@library.com"
echo "  Password: admin123"
echo ""
echo "⚠️  IMPORTANT: Change the admin password immediately!"
echo ""
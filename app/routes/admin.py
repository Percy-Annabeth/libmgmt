from flask import Blueprint, request, jsonify, send_file
from werkzeug.utils import secure_filename
import os
from app import db
from app.models import User, UploadLog
from app.auth.jwt_handler import admin_required
from app.services.dashboard_service import DashboardService
from app.utils.excel_handler import ExcelHandler
from config import Config

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def get_dashboard(current_user):
    """Get admin dashboard statistics"""
    stats = DashboardService.get_admin_stats()
    return jsonify(stats), 200

@admin_bp.route('/upload/books', methods=['POST'])
@admin_required
def upload_books(current_user):
    """Upload books from Excel file"""
    if 'file' not in request.files:
        return jsonify({'message': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'message': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'message': 'Invalid file type. Only .xlsx and .xls allowed'}), 400
    
    # Save file
    filename = secure_filename(file.filename)
    filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    file.save(filepath)
    
    # Process file
    upload_log = ExcelHandler.process_books_upload(filepath, current_user.id)
    
    # Clean up file
    try:
        os.remove(filepath)
    except:
        pass
    
    return jsonify({
        'message': 'File processed',
        'upload_log': upload_log.to_dict()
    }), 200

@admin_bp.route('/upload/users', methods=['POST'])
@admin_required
def upload_users(current_user):
    """Upload users from Excel file"""
    if 'file' not in request.files:
        return jsonify({'message': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'message': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'message': 'Invalid file type. Only .xlsx and .xls allowed'}), 400
    
    filename = secure_filename(file.filename)
    filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    file.save(filepath)
    
    upload_log = ExcelHandler.process_users_upload(filepath, current_user.id)
    
    try:
        os.remove(filepath)
    except:
        pass
    
    return jsonify({
        'message': 'File processed',
        'upload_log': upload_log.to_dict()
    }), 200

@admin_bp.route('/upload-logs', methods=['GET'])
@admin_required
def get_upload_logs(current_user):
    """Get upload logs"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = UploadLog.query.order_by(
        UploadLog.created_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'logs': [log.to_dict() for log in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@admin_bp.route('/export/books', methods=['GET'])
@admin_required
def export_books(current_user):
    """Export books to Excel"""
    output = ExcelHandler.export_books()
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='books_export.xlsx'
    )

@admin_bp.route('/export/users', methods=['GET'])
@admin_required
def export_users(current_user):
    """Export users to Excel"""
    output = ExcelHandler.export_users()
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='users_export.xlsx'
    )

@admin_bp.route('/export/borrow-records', methods=['GET'])
@admin_required
def export_borrow_records(current_user):
    """Export borrow records to Excel"""
    from datetime import datetime
    
    status = request.args.get('status')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if start_date:
        start_date = datetime.fromisoformat(start_date)
    if end_date:
        end_date = datetime.fromisoformat(end_date)
    
    output = ExcelHandler.export_borrow_records(status, start_date, end_date)
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='borrow_records_export.xlsx'
    )

@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_users(current_user):
    """Get all users"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    search = request.args.get('search', '')
    
    query = User.query
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            db.or_(
                User.email.ilike(search_term),
                User.username.ilike(search_term),
                User.full_name.ilike(search_term)
            )
        )
    
    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'users': [user.to_dict() for user in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(current_user, user_id):
    """Update user details"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    data = request.get_json()
    
    if 'full_name' in data:
        user.full_name = data['full_name']
    if 'phone' in data:
        user.phone = data['phone']
    if 'address' in data:
        user.address = data['address']
    if 'role' in data and data['role'] in ['user', 'super_admin']:
        user.role = data['role']
    if 'is_active' in data:
        user.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify({
        'message': 'User updated successfully',
        'user': user.to_dict()
    }), 200

@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(current_user, user_id):
    """Delete user"""
    if user_id == current_user.id:
        return jsonify({'message': 'Cannot delete yourself'}), 400
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    # Check for active borrows
    from app.models import BorrowRecord
    active_borrows = BorrowRecord.query.filter_by(
        user_id=user_id,
        status='borrowed'
    ).first()
    
    if active_borrows:
        return jsonify({'message': 'Cannot delete user with active borrows'}), 400
    
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({'message': 'User deleted successfully'}), 200
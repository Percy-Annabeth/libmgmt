from flask import Blueprint, request, jsonify
from app.auth.jwt_handler import token_required, admin_required
from app.services.borrow_service import BorrowService

borrow_bp = Blueprint('borrow', __name__, url_prefix='/api/borrow')

@borrow_bp.route('/request', methods=['POST'])
@token_required
def request_borrow(current_user):
    """Request to borrow a book"""
    data = request.get_json()
    book_id = data.get('book_id')
    
    if not book_id:
        return jsonify({'message': 'Book ID is required'}), 400
    
    record, error = BorrowService.request_borrow(current_user.id, book_id)
    
    if error:
        return jsonify({'message': error}), 400
    
    return jsonify({
        'message': 'Borrow request submitted successfully',
        'record': record
    }), 201

@borrow_bp.route('/my-borrows', methods=['GET'])
@token_required
def get_my_borrows(current_user):
    """Get current user's borrow records"""
    status = request.args.get('status')
    records = BorrowService.get_user_borrows(current_user.id, status)
    return jsonify({'records': records}), 200

@borrow_bp.route('/return/<int:record_id>', methods=['POST'])
@token_required
def return_book(current_user, record_id):
    """Return a borrowed book"""
    record, error = BorrowService.return_book(record_id)
    
    if error:
        return jsonify({'message': error}), 400
    
    # Verify the record belongs to current user (unless admin)
    if record['user']['id'] != current_user.id and not current_user.is_admin():
        return jsonify({'message': 'Unauthorized'}), 403
    
    return jsonify({
        'message': 'Book returned successfully',
        'record': record
    }), 200

@borrow_bp.route('/requests', methods=['GET'])
@admin_required
def get_all_requests(current_user):
    """Get all borrow requests (Admin only)"""
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    result = BorrowService.get_all_requests(status, page, per_page)
    return jsonify(result), 200

@borrow_bp.route('/approve/<int:record_id>', methods=['POST'])
@admin_required
def approve_request(current_user, record_id):
    """Approve a borrow request (Admin only)"""
    record, error = BorrowService.approve_request(record_id, current_user.id)
    
    if error:
        return jsonify({'message': error}), 400
    
    return jsonify({
        'message': 'Request approved successfully',
        'record': record
    }), 200

@borrow_bp.route('/reject/<int:record_id>', methods=['POST'])
@admin_required
def reject_request(current_user, record_id):
    """Reject a borrow request (Admin only)"""
    data = request.get_json()
    reason = data.get('reason', '') if data else ''
    
    record, error = BorrowService.reject_request(record_id, current_user.id, reason)
    
    if error:
        return jsonify({'message': error}), 400
    
    return jsonify({
        'message': 'Request rejected',
        'record': record
    }), 200

@borrow_bp.route('/overdue', methods=['GET'])
@admin_required
def get_overdue_books(current_user):
    """Get all overdue books (Admin only)"""
    records = BorrowService.get_overdue_books()
    return jsonify({'records': records}), 200

@borrow_bp.route('/fine-paid/<int:record_id>', methods=['POST'])
@admin_required
def mark_fine_paid(current_user, record_id):
    """Mark fine as paid (Admin only)"""
    record, error = BorrowService.mark_fine_paid(record_id)
    
    if error:
        return jsonify({'message': error}), 400
    
    return jsonify({
        'message': 'Fine marked as paid',
        'record': record
    }), 200
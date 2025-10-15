from flask import Blueprint, jsonify
from app.auth.jwt_handler import token_required
from app.services.dashboard_service import DashboardService

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')

@dashboard_bp.route('/user', methods=['GET'])
@token_required
def get_user_dashboard(current_user):
    """Get user dashboard statistics"""
    stats = DashboardService.get_user_stats(current_user.id)
    return jsonify(stats), 200
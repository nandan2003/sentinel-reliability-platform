from flask import Blueprint, request, jsonify

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Simulates user login.
    POTENTIAL BUG: Accessing 'username' without .get() could cause KeyError.
    """
    data = request.json
    # In a legacy app, this might be missing validation
    username = data['username'] 
    
    if username == "admin":
        return jsonify({"token": "admin-token-123", "role": "admin"})
    
    return jsonify({"error": "Invalid credentials"}), 401

from flask import Blueprint, request, jsonify

billing_bp = Blueprint('billing', __name__)

@billing_bp.route('/invoice', methods=['POST'])
def generate_invoice():
    data = request.json
    price = data.get('price')
    tax_rate = data.get('tax')
    
    # POTENTIAL BUG: TypeError if 'tax' is passed as a string "0.2" from frontend
    total = price + (price * tax_rate)
    
    return jsonify({"total": total, "currency": "USD"})

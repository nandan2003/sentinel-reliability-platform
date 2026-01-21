from flask import Blueprint, request, jsonify

inventory_bp = Blueprint('inventory', __name__)

# Mock DB for inventory
STOCK = {"laptop": 10, "mouse": 0}

@inventory_bp.route('/check', methods=['GET'])
def check_stock():
    item_id = request.args.get('item')
    # POTENTIAL BUG: If item_id is None, this crashes if we try to access STOCK
    if not item_id:
         # Bad practice: Returning a 500 implicitly by raising error instead of 400
         raise ValueError("Item ID is required")
         
    qty = STOCK.get(item_id, 0)
    return jsonify({"item": item_id, "stock": qty})

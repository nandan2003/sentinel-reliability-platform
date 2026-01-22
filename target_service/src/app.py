from flask import Flask, request, jsonify
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# --- ROUTE 1: INVENTORY (Fixed Logic) ---
@app.route('/inventory/check', methods=['POST'])
def inventory_check():
    data = request.json
    item_id = data.get('item_id') 
    if not item_id:
        return jsonify({"error": "item_id required"}), 400
    return jsonify({"status": "in_stock", "id": item_id})

# --- ROUTE 2: BILLING (Fixed Type Error) ---
@app.route('/billing/invoice', methods=['POST'])
def billing_invoice():
    data = request.json
    try:
        price = float(data.get('price', 0))
        tax = float(data.get('tax', 0))
        total = price + (price * tax)
        return jsonify({"total": total})
    except ValueError:
        return jsonify({"error": "Invalid number format"}), 400

# --- ROUTE 3: MATH (Fixed ZeroDivision) ---
@app.route('/math/roi', methods=['POST'])
def calculate_roi():
    data = request.json
    revenue = float(data.get('revenue', 0))
    cost = float(data.get('cost', 0))
    if cost == 0:
        return jsonify({"error": "Cost cannot be zero"}), 400
    roi = (revenue - cost) / cost
    return jsonify({'roi': roi})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

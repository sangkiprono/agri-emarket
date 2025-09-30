import sqlite3

def debug_database():
    conn = sqlite3.connect('agri_emarket.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    print("=== ALL USERS ===")
    users = cursor.execute("SELECT id, username, user_type, is_approved, full_name FROM users").fetchall()
    for user in users:
        print(f"ID: {user['id']}, Username: {user['username']}, Type: {user['user_type']}, Approved: {user['is_approved']}, Name: {user['full_name']}")
    
    print(f"\n=== TOTAL USERS: {len(users)} ===")
    
    print("\n=== PENDING FARMERS (should appear in admin) ===")
    pending_farmers = cursor.execute("SELECT * FROM users WHERE user_type = 'farmer' AND is_approved = 0").fetchall()
    print(f"Pending farmers count: {len(pending_farmers)}")
    for farmer in pending_farmers:
        print(f"Pending: {farmer['username']} - {farmer['full_name']}")
    
    conn.close()
    @app.route('/update-cart/<int:product_id>', methods=['POST'])
def update_cart_item(product_id):
    if 'user_id' not in session or session['user_type'] != 'buyer':
        return jsonify({'success': False, 'message': 'Please login as a buyer.'})
    
    data = request.get_json()
    new_quantity = data.get('quantity', 1)    git add .
    
    if 'cart' not in session:
        session['cart'] = []
    
    cart = session['cart']
    
    # Find the item and update quantity
    for item in cart:
        if item['product_id'] == product_id:
            # Check product availability
            conn = get_db_connection()
            product = conn.execute('SELECT availability FROM products WHERE id = ?', (product_id,)).fetchone()
            conn.close()
            
            if product and new_quantity <= product['availability']:
                item['quantity'] = new_quantity
                session['cart'] = cart
                session.modified = True
                return jsonify({'success': True, 'message': 'Quantity updated!'})
            else:
                return jsonify({'success': False, 'message': 'Requested quantity exceeds available stock.'})
    
    return jsonify({'success': False, 'message': 'Product not found in cart.'})

@app.route('/remove-from-cart/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    if 'user_id' not in session or session['user_type'] != 'buyer':
        return jsonify({'success': False, 'message': 'Please login as a buyer.'})
    
    if 'cart' not in session:
        session['cart'] = []
    
    cart = session['cart']
    
    # Remove the item
    session['cart'] = [item for item in cart if item['product_id'] != product_id]
    session.modified = True
    
    return jsonify({'success': True, 'message': 'Item removed from cart!'})

@app.route('/clear-cart', methods=['POST'])
def clear_cart():
    if 'user_id' not in session or session['user_type'] != 'buyer':
        return jsonify({'success': False, 'message': 'Please login as a buyer.'})
    
    session['cart'] = []
    session.modified = True
    
    return jsonify({'success': True, 'message': 'Cart cleared!'})
@app.route('/products')
def products():
    return render_template('products.html')  # Remove any extra parameters for now

if __name__ == '__main__':
    debug_database()
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta

app = Flask(__name__)
app.secret_key = 'agri-emarket-secret-key-2024'
app.permanent_session_lifetime = timedelta(days=1)

def get_db_connection():
    conn = sqlite3.connect('agri_emarket.db')
    conn.row_factory = sqlite3.Row
    return conn

def create_default_admin():
    conn = get_db_connection()
    admin_exists = conn.execute('SELECT id FROM users WHERE user_type = "admin"').fetchone()
    
    if not admin_exists:
        hashed_password = generate_password_hash('admin123')
        conn.execute('''
            INSERT INTO users (username, email, password, user_type, full_name, is_approved)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', ('admin', 'admin@agriemarket.com', hashed_password, 'admin', 'System Administrator', 1))
        conn.commit()
        print("✅ Default admin created: username='admin', password='admin123'")
    
    conn.close()

# Initialize database if it doesn't exist
if not os.path.exists('agri_emarket.db'):
    from database.init_db import init_database
    init_database()

create_default_admin()

@app.route('/')
def index():
    conn = get_db_connection()
    products = conn.execute('''
        SELECT p.*, u.full_name as farmer_name, u.location as farmer_location 
        FROM products p 
        JOIN users u ON p.farmer_id = u.id 
        WHERE p.is_approved = 1 
        ORDER BY p.created_at DESC 
        LIMIT 8
    ''').fetchall()
    conn.close()
    
    # Debug: Check if products are being fetched
    print(f"🛒 Index page - Products found: {len(products)}")
    for product in products:
        print(f"🛒 Product: {product['name']} by {product['farmer_name']}")
    
    return render_template('index.html', products=products)

@app.route('/products')
def products():
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    
    conn = get_db_connection()
    
    query = '''
        SELECT p.*, u.full_name as farmer_name, u.location as farmer_location 
        FROM products p 
        JOIN users u ON p.farmer_id = u.id 
        WHERE p.is_approved = 1
    '''
    params = []
    
    if category:
        query += ' AND p.category = ?'
        params.append(category)
    
    if search:
        query += ' AND (p.name LIKE ? OR p.description LIKE ? OR u.full_name LIKE ?)'
        params.extend([f'%{search}%', f'%{search}%', f'%{search}%'])
    
    query += ' ORDER BY p.created_at DESC'
    
    products = conn.execute(query, params).fetchall()
    categories = conn.execute('SELECT DISTINCT category FROM products WHERE category IS NOT NULL').fetchall()
    conn.close()
    
    return render_template('products.html', products=products, categories=categories, 
                         selected_category=category, search_query=search)

@app.route('/register', methods=['GET', 'POST'])
def register():
    print(f"📝 Register route called. Method: {request.method}")
    
    if request.method == 'POST':
        print("✅ Registration form submitted via POST")
        print(f"📋 Form data: {request.form}")
        
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        full_name = request.form['full_name']
        user_type = request.form['user_type']
        location = request.form.get('location', '')
        farm_details = request.form.get('farm_details', '')
        contact = request.form.get('contact', '')
        
        print(f"👤 Registration attempt - Username: {username}, Email: {email}, Type: {user_type}")
        
        conn = get_db_connection()
        
        existing_user = conn.execute(
            'SELECT id FROM users WHERE username = ? OR email = ?', 
            (username, email)
        ).fetchone()
        
        if existing_user:
            print("❌ User already exists!")
            flash('Username or email already exists!', 'error')
            conn.close()
            return render_template('register.html')
        
        hashed_password = generate_password_hash(password)
        is_approved = True if user_type == 'buyer' else False
        
        print(f"🔑 Creating user with approval: {is_approved}")
        
        conn.execute('''
            INSERT INTO users (username, email, password, user_type, full_name, location, farm_details, contact, is_approved)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (username, email, hashed_password, user_type, full_name, location, farm_details, contact, is_approved))
        
        conn.commit()
        conn.close()
        
        print("✅ User registered successfully!")
        
        if user_type == 'farmer':
            flash('Registration successful! Your farmer account is pending admin approval.', 'success')
        else:
            flash('Registration successful! You can now login and start shopping.', 'success')
        
        return redirect(url_for('login'))
    else:
        print("ℹ️  Registration page loaded via GET")
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    print(f"🔐 Login route called. Method: {request.method}")
    
    if request.method == 'POST':
        print("✅ Form submitted via POST")
        username = request.form['username']
        password = request.form['password']
        
        print(f"🔐 Login attempt - Username: {username}")
        
        conn = get_db_connection()
        user = conn.execute(
            'SELECT * FROM users WHERE username = ?', (username,)
        ).fetchone()
        conn.close()
        
        if user:
            print(f"✅ User found: {user['username']}")
            print(f"🔑 Stored password hash: {user['password']}")
            
            if check_password_hash(user['password'], password):
                print(f"🎉 Password correct!")
                
                if not user['is_approved']:
                    print("❌ User not approved")
                    flash('Your account is pending admin approval. Please wait for approval.', 'error')
                    return render_template('login.html')
                
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['user_type'] = user['user_type']
                session['full_name'] = user['full_name']
                session['is_approved'] = user['is_approved']
                
                print(f"🎉 Login successful! User: {user['full_name']}, Type: {user['user_type']}")
                print(f"📋 Session data: {dict(session)}")
                
                flash(f'Welcome back, {user["full_name"]}!', 'success')
                
                # Redirect based on user type
                if user['user_type'] == 'admin':
                    print("🔄 Redirecting to admin dashboard...")
                    return redirect(url_for('admin_dashboard'))
                elif user['user_type'] == 'farmer':
                    print("🔄 Redirecting to farmer dashboard...")
                    return redirect(url_for('farmer_dashboard'))
                else:
                    print("🔄 Redirecting to buyer dashboard...")
                    return redirect(url_for('buyer_dashboard'))
            else:
                print(f"❌ Password incorrect!")
                flash('Invalid username or password!', 'error')
        else:
            print(f"❌ User not found!")
            flash('Invalid username or password!', 'error')
    else:
        print("ℹ️  Login page loaded via GET")
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please login to access dashboard.', 'error')
        return redirect(url_for('login'))
    
    # Redirect based on user type
    if session['user_type'] == 'farmer':
        return redirect(url_for('farmer_dashboard'))
    elif session['user_type'] == 'buyer':
        return redirect(url_for('buyer_dashboard'))
    elif session['user_type'] == 'admin':
        return redirect(url_for('admin_dashboard'))
    else:
        return redirect(url_for('index'))

@app.route('/farmer/dashboard')
def farmer_dashboard():
    if 'user_id' not in session or session['user_type'] != 'farmer':
        flash('Please login as a farmer to access the dashboard.', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    products = conn.execute(
        'SELECT * FROM products WHERE farmer_id = ? ORDER BY created_at DESC', 
        (session['user_id'],)
    ).fetchall()
    
    orders = conn.execute('''
        SELECT o.*, u.full_name as buyer_name 
        FROM orders o 
        JOIN order_items oi ON o.id = oi.order_id 
        JOIN products p ON oi.product_id = p.id 
        JOIN users u ON o.buyer_id = u.id 
        WHERE p.farmer_id = ?
        GROUP BY o.id
        ORDER BY o.created_at DESC
    ''', (session['user_id'],)).fetchall()
    
    total_products = len(products)
    total_orders = len(orders)
    pending_orders = sum(1 for order in orders if order['status'] == 'pending')
    
    conn.close()
    
    return render_template('dashboard.html', 
                         products=products, 
                         orders=orders,
                         total_products=total_products,
                         total_orders=total_orders,
                         pending_orders=pending_orders)

@app.route('/buyer/dashboard')
def buyer_dashboard():
    if 'user_id' not in session or session['user_type'] != 'buyer':
        flash('Please login as a buyer to access the dashboard.', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    # Get cart count
    cart_count = len(session.get('cart', []))
    
    # Get order stats
    orders = conn.execute(
        'SELECT * FROM orders WHERE buyer_id = ? ORDER BY created_at DESC',
        (session['user_id'],)
    ).fetchall()
    
    order_count = len(orders)
    pending_orders = sum(1 for order in orders if order['status'] == 'pending')
    completed_orders = sum(1 for order in orders if order['status'] == 'completed')
    recent_orders = orders[:5]  # Last 5 orders
    
    # Get recommended products (recently added approved products)
    recommended_products = conn.execute('''
        SELECT p.*, u.full_name as farmer_name 
        FROM products p 
        JOIN users u ON p.farmer_id = u.id 
        WHERE p.is_approved = 1 
        ORDER BY p.created_at DESC 
        LIMIT 4
    ''').fetchall()
    
    conn.close()
    
    return render_template('buyer_dashboard.html',
                         cart_count=cart_count,
                         order_count=order_count,
                         pending_orders=pending_orders,
                         completed_orders=completed_orders,
                         recent_orders=recent_orders,
                         recommended_products=recommended_products)

@app.route('/admin')
def admin_dashboard():
    if 'user_id' not in session or session['user_type'] != 'admin':
        flash('Admin access required!', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    pending_farmers = conn.execute(
        'SELECT * FROM users WHERE user_type = "farmer" AND is_approved = 0'
    ).fetchall()
    
    pending_products = conn.execute(
        'SELECT p.*, u.full_name, u.username FROM products p JOIN users u ON p.farmer_id = u.id WHERE p.is_approved = 0'
    ).fetchall()
    
    # Debug info
    print(f"🔍 Admin Dashboard - Pending farmers: {len(pending_farmers)}")
    print(f"🔍 Admin Dashboard - Pending products: {len(pending_products)}")
    for product in pending_products:
        print(f"🔍 Pending product: '{product['name']}' by {product['full_name']} (ID: {product['id']})")
    
    stats = {
        'total_users': conn.execute('SELECT COUNT(*) FROM users').fetchone()[0],
        'total_products': conn.execute('SELECT COUNT(*) FROM products').fetchone()[0],
        'total_orders': conn.execute('SELECT COUNT(*) FROM orders').fetchone()[0],
        'total_farmers': conn.execute('SELECT COUNT(*) FROM users WHERE user_type = "farmer"').fetchone()[0],
        'pending_farmers': len(pending_farmers),
        'pending_products': len(pending_products)
    }
    
    conn.close()
    
    return render_template('admin.html', 
                         pending_farmers=pending_farmers, 
                         pending_products=pending_products,
                         stats=stats)

@app.route('/add-product', methods=['GET', 'POST'])
def add_product():
    if 'user_id' not in session or session['user_type'] != 'farmer':
        flash('Please login as a farmer to add products.', 'error')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = float(request.form['price'])
        unit = request.form['unit']
        availability = int(request.form['availability'])
        category = request.form['category']
        
        print(f"🆕 Adding product: {name} by farmer ID: {session['user_id']}")
        
        conn = get_db_connection()
        
        # FIXED: Explicitly set is_approved to 0 for farmer products
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO products (name, description, price, unit, availability, category, farmer_id, is_approved)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, description, price, unit, availability, category, session['user_id'], 0))
        
        conn.commit()
        
        # Verify the product was created with is_approved = 0
        new_product = conn.execute(
            'SELECT * FROM products WHERE name = ? AND farmer_id = ? ORDER BY id DESC LIMIT 1', 
            (name, session['user_id'])
        ).fetchone()
        
        print(f"✅ Product added - ID: {new_product['id']}, Name: {new_product['name']}, Approved: {new_product['is_approved']}")
        
        conn.close()
        
        flash('Product added successfully! Waiting for admin approval.', 'success')
        return redirect(url_for('farmer_dashboard'))
    
    return render_template('add_product.html')

@app.route('/approve-user/<int:user_id>')
def approve_user(user_id):
    if 'user_id' not in session or session['user_type'] != 'admin':
        flash('Admin access required!', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    conn.execute('UPDATE users SET is_approved = 1 WHERE id = ?', (user_id,))
    conn.commit()
    conn.close()
    
    flash('User approved successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/approve-product/<int:product_id>')
def approve_product(product_id):
    if 'user_id' not in session or session['user_type'] != 'admin':
        flash('Admin access required!', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    conn.execute('UPDATE products SET is_approved = 1 WHERE id = ?', (product_id,))
    conn.commit()
    conn.close()
    
    flash('Product approved successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/cart')
def cart():
    if 'user_id' not in session or session['user_type'] != 'buyer':
        flash('Please login as a buyer to view your cart.', 'error')
        return redirect(url_for('login'))
    
    cart_items = session.get('cart', [])
    conn = get_db_connection()
    
    cart_products = []
    total = 0
    for item in cart_items:
        product = conn.execute('SELECT * FROM products WHERE id = ?', (item['product_id'],)).fetchone()
        if product:
            item_total = product['price'] * item['quantity']
            cart_products.append({
                'product': product,
                'quantity': item['quantity'],
                'item_total': item_total
            })
            total += item_total
    
    conn.close()
    return render_template('cart.html', cart_products=cart_products, total=total)

@app.route('/add-to-cart/<int:product_id>')
def add_to_cart(product_id):
    if 'user_id' not in session or session['user_type'] != 'buyer':
        return jsonify({'success': False, 'message': 'Please login as a buyer to add items to cart.'})
    
    conn = get_db_connection()
    product = conn.execute('SELECT * FROM products WHERE id = ? AND is_approved = 1', (product_id,)).fetchone()
    conn.close()
    
    if not product:
        return jsonify({'success': False, 'message': 'Product not found or not available.'})
    
    if 'cart' not in session:
        session['cart'] = []
    
    cart = session['cart']
    
    for item in cart:
        if item['product_id'] == product_id:
            item['quantity'] += 1
            session['cart'] = cart
            session.modified = True
            return jsonify({'success': True, 'message': 'Product quantity updated in cart!', 'cart_count': len(cart)})
    
    cart.append({'product_id': product_id, 'quantity': 1})
    session['cart'] = cart
    session.modified = True
    
    return jsonify({'success': True, 'message': 'Product added to cart!', 'cart_count': len(cart)})

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'user_id' not in session or session['user_type'] != 'buyer':
        flash('Please login as a buyer to checkout.', 'error')
        return redirect(url_for('login'))
    
    cart_items = session.get('cart', [])
    if not cart_items:
        flash('Your cart is empty!', 'error')
        return redirect(url_for('cart'))
    
    conn = get_db_connection()
    
    if request.method == 'POST':
        delivery_address = request.form['delivery_address']
        payment_method = request.form['payment_method']
        
        total = 0
        cart_products = []
        for item in cart_items:
            product = conn.execute('SELECT * FROM products WHERE id = ?', (item['product_id'],)).fetchone()
            if product:
                item_total = product['price'] * item['quantity']
                cart_products.append({
                    'product': product,
                    'quantity': item['quantity'],
                    'item_total': item_total
                })
                total += item_total
        
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO orders (buyer_id, total_amount, delivery_address, status)
            VALUES (?, ?, ?, ?)
        ''', (session['user_id'], total, delivery_address, 'pending'))
        
        order_id = cursor.lastrowid
        
        for item in cart_products:
            cursor.execute('''
                INSERT INTO order_items (order_id, product_id, quantity, price)
                VALUES (?, ?, ?, ?)
            ''', (order_id, item['product']['id'], item['quantity'], item['product']['price']))
        
        cursor.execute('''
            INSERT INTO payments (order_id, amount, payment_method, status)
            VALUES (?, ?, ?, ?)
        ''', (order_id, total, payment_method, 'pending'))
        
        conn.commit()
        conn.close()
        
        session['cart'] = []
        session.modified = True
        
        flash('Order placed successfully! Thank you for your purchase.', 'success')
        return redirect(url_for('index'))
    
    cart_products = []
    total = 0
    for item in cart_items:
        product = conn.execute('SELECT * FROM products WHERE id = ?', (item['product_id'],)).fetchone()
        if product:
            item_total = product['price'] * item['quantity']
            cart_products.append({
                'product': product,
                'quantity': item['quantity'],
                'item_total': item_total
            })
            total += item_total
    
    conn.close()
    return render_template('checkout.html', cart_products=cart_products, total=total)

@app.route('/edit-product/<int:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    if 'user_id' not in session or session['user_type'] != 'farmer':
        flash('Please login as a farmer to edit products.', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    # Check if product belongs to current farmer
    product = conn.execute(
        'SELECT * FROM products WHERE id = ? AND farmer_id = ?', 
        (product_id, session['user_id'])
    ).fetchone()
    
    if not product:
        flash('Product not found or access denied.', 'error')
        conn.close()
        return redirect(url_for('farmer_dashboard'))
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = float(request.form['price'])
        unit = request.form['unit']
        availability = int(request.form['availability'])
        category = request.form['category']
        
        conn.execute('''
            UPDATE products 
            SET name = ?, description = ?, price = ?, unit = ?, availability = ?, category = ?, is_approved = 0
            WHERE id = ?
        ''', (name, description, price, unit, availability, category, product_id))
        conn.commit()
        conn.close()
        
        flash('Product updated successfully! Waiting for admin re-approval.', 'success')
        return redirect(url_for('farmer_dashboard'))
    
    conn.close()
    return render_template('edit_product.html', product=product)

@app.route('/delete-product/<int:product_id>')
def delete_product(product_id):
    if 'user_id' not in session or session['user_type'] != 'farmer':
        flash('Please login as a farmer to delete products.', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    # Check if product belongs to current farmer
    product = conn.execute(
        'SELECT * FROM products WHERE id = ? AND farmer_id = ?', 
        (product_id, session['user_id'])
    ).fetchone()
    
    if product:
        conn.execute('DELETE FROM products WHERE id = ?', (product_id,))
        conn.commit()
        flash('Product deleted successfully!', 'success')
    else:
        flash('Product not found or access denied.', 'error')
    
    conn.close()
    return redirect(url_for('farmer_dashboard'))

# Debug route to check all products
@app.route('/debug-products')
def debug_products():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return "Admin access required"
    
    conn = get_db_connection()
    products = conn.execute('''
        SELECT p.*, u.username as farmer_username, u.full_name as farmer_name 
        FROM products p 
        JOIN users u ON p.farmer_id = u.id
        ORDER BY p.is_approved, p.created_at DESC
    ''').fetchall()
    
    result = []
    for product in products:
        result.append({
            'id': product['id'],
            'name': product['name'],
            'is_approved': product['is_approved'],
            'farmer': product['farmer_name'],
            'created_at': product['created_at']
        })
    
    conn.close()
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
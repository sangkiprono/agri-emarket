import sqlite3
from werkzeug.security import generate_password_hash

def seed_data():
    conn = sqlite3.connect('agri_emarket.db')
    cursor = conn.cursor()
    
    # Clear existing data (optional - be careful in production!)
    cursor.execute('DELETE FROM products')
    cursor.execute('DELETE FROM users WHERE username != "admin"')
    
    # Add sample farmers
    farmers = [
        ('farmer_john', 'john@farm.com', generate_password_hash('password123'), 'farmer', 'John Smith', 'Nairobi, Kenya', 'Organic farm specializing in vegetables and fruits', '+254700111222', True),
        ('farmer_mary', 'mary@farm.com', generate_password_hash('password123'), 'farmer', 'Mary Johnson', 'Kisumu, Kenya', 'Fruit orchard with various tropical fruits', '+254700333444', True),
        ('green_valley', 'info@greenvalley.com', generate_password_hash('password123'), 'farmer', 'Green Valley Farms', 'Nakuru, Kenya', 'Large-scale grain and vegetable farm', '+254700555666', True),
    ]
    
    for farmer in farmers:
        cursor.execute('''
            INSERT INTO users (username, email, password, user_type, full_name, location, farm_details, contact, is_approved)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', farmer)
    
    # Add sample buyers - FIXED: removed farm_details for buyers
    buyers = [
        ('buyer_david', 'david@email.com', generate_password_hash('password123'), 'buyer', 'David Brown', 'Nairobi, Kenya', '+254700777888', True),
        ('buyer_sarah', 'sarah@email.com', generate_password_hash('password123'), 'buyer', 'Sarah Wilson', 'Mombasa, Kenya', '+254700999000', True),
    ]
    
    for buyer in buyers:
        cursor.execute('''
            INSERT INTO users (username, email, password, user_type, full_name, location, contact, is_approved)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', buyer)
    
    # Get farmer IDs
    cursor.execute('SELECT id FROM users WHERE user_type = "farmer"')
    farmer_ids = [row[0] for row in cursor.fetchall()]
    
    # Add sample products
    products = [
        # Farmer John's products
        ('Fresh Tomatoes', 'Organic red tomatoes, freshly harvested daily', 2.50, 'kg', 100, 'vegetables', 'tomato.jpg', farmer_ids[0], True),
        ('Carrots', 'Sweet orange carrots, pesticide-free', 1.80, 'kg', 50, 'vegetables', 'carrot.jpg', farmer_ids[0], True),
        ('Spinach', 'Fresh green spinach, rich in iron', 1.20, 'bunch', 30, 'vegetables', 'spinach.jpg', farmer_ids[0], True),
        
        # Farmer Mary's products
        ('Apples', 'Sweet red apples from our orchard', 3.00, 'kg', 75, 'fruits', 'apple.jpg', farmer_ids[1], True),
        ('Bananas', 'Ripe yellow bananas, perfect for eating', 1.50, 'bunch', 30, 'fruits', 'banana.jpg', farmer_ids[1], True),
        ('Mangoes', 'Sweet Kenyan mangoes in season', 2.00, 'kg', 40, 'fruits', 'mango.jpg', farmer_ids[1], True),
        
        # Green Valley Farms products
        ('Maize', 'Dry maize grains for flour', 0.80, 'kg', 200, 'grains', 'maize.jpg', farmer_ids[2], True),
        ('Wheat', 'High-quality wheat grains', 1.20, 'kg', 150, 'grains', 'wheat.jpg', farmer_ids[2], True),
        ('Milk', 'Fresh cow milk, daily delivery', 1.20, 'liter', 40, 'dairy', 'milk.jpg', farmer_ids[2], True),
        ('Eggs', 'Farm fresh eggs', 0.30, 'piece', 100, 'dairy', 'eggs.jpg', farmer_ids[2], True),
    ]
    
    for product in products:
        cursor.execute('''
            INSERT INTO products (name, description, price, unit, availability, category, image_path, farmer_id, is_approved)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', product)
    
    conn.commit()
    conn.close()
    print("✅ Sample data seeded successfully!")

if __name__ == '__main__':
    seed_data()
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from datetime import datetime, timedelta
import sqlite3
import hashlib
import os

app = Flask(__name__)
app.secret_key = 'restaurant_secret_key_2024'

# Database initialization
def init_db():
    conn = sqlite3.connect('restaurant.db')
    
    # Users table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tables table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS tables (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_number INTEGER UNIQUE NOT NULL,
            capacity INTEGER NOT NULL,
            status TEXT DEFAULT 'available'
        )
    ''')
    
    # Menu items table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            category TEXT NOT NULL,
            available BOOLEAN DEFAULT 1
        )
    ''')
    
    # Orders table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_id INTEGER,
            waiter_id INTEGER,
            status TEXT DEFAULT 'pending',
            total_amount REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (table_id) REFERENCES tables (id),
            FOREIGN KEY (waiter_id) REFERENCES users (id)
        )
    ''')
    
    # Order items table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            menu_item_id INTEGER,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (menu_item_id) REFERENCES menu_items (id)
        )
    ''')
    
    # Inventory table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit TEXT NOT NULL,
            min_quantity INTEGER DEFAULT 0,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Feedback table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT,
            rating INTEGER NOT NULL,
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert default data
    result = conn.execute("SELECT COUNT(*) FROM users")
    if result.fetchone()[0] == 0:
        # Default admin user
        admin_password = hashlib.sha256('admin123'.encode()).hexdigest()
        conn.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", 
                      ('admin', admin_password, 'admin'))
        
        # Default waiter user
        waiter_password = hashlib.sha256('waiter123'.encode()).hexdigest()
        conn.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", 
                      ('waiter', waiter_password, 'waiter'))
    
    # Insert default tables
    result = conn.execute("SELECT COUNT(*) FROM tables")
    if result.fetchone()[0] == 0:
        for i in range(1, 11):
            conn.execute("INSERT INTO tables (table_number, capacity) VALUES (?, ?)", (i, 4))
    
    # Insert sample menu items
    result = conn.execute("SELECT COUNT(*) FROM menu_items")
    if result.fetchone()[0] == 0:
        menu_items = [
            ('Margherita Pizza', 'Classic tomato and mozzarella pizza', 12.99, 'Main Course'),
            ('Chicken Burger', 'Grilled chicken burger with fries', 9.99, 'Main Course'),
            ('Caesar Salad', 'Fresh lettuce with caesar dressing', 7.99, 'Appetizer'),
            ('Chocolate Cake', 'Rich chocolate cake with cream', 5.99, 'Dessert'),
            ('Coca Cola', 'Refreshing soft drink', 2.99, 'Beverage'),
            ('Coffee', 'Hot coffee', 3.99, 'Beverage')
        ]
        for item in menu_items:
            conn.execute("INSERT INTO menu_items (name, description, price, category) VALUES (?, ?, ?, ?)", item)
    
    # Insert sample inventory
    result = conn.execute("SELECT COUNT(*) FROM inventory")
    if result.fetchone()[0] == 0:
        inventory_items = [
            ('Tomatoes', 50, 'kg'),
            ('Chicken', 30, 'kg'),
            ('Lettuce', 20, 'kg'),
            ('Cheese', 25, 'kg'),
            ('Flour', 100, 'kg'),
            ('Coffee Beans', 15, 'kg')
        ]
        for item in inventory_items:
            conn.execute("INSERT INTO inventory (item_name, quantity, unit) VALUES (?, ?, ?)", item)
    
    conn.commit()
    conn.close()

# Initialize database
init_db()

# Helper functions
def get_db_connection():
    conn = sqlite3.connect('restaurant.db')
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def check_session():
    if 'user_id' not in session:
        return False
    if 'last_activity' in session:
        last_activity = datetime.fromisoformat(session['last_activity'])
        if datetime.now() - last_activity > timedelta(hours=2):
            session.clear()
            return False
    session['last_activity'] = datetime.now().isoformat()
    return True

# Routes
@app.route('/')
def index():
    if not check_session():
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = hash_password(request.form['password'])
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', 
                          (username, password)).fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session['last_activity'] = datetime.now().isoformat()
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password!', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if not check_session():
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    # Get daily sales
    today = datetime.now().strftime('%Y-%m-%d')
    daily_sales = conn.execute('''
        SELECT SUM(total_amount) as total FROM orders 
        WHERE DATE(created_at) = ? AND status = 'completed'
    ''', (today,)).fetchone()
    
    # Get pending orders
    pending_orders = conn.execute('''
        SELECT o.*, t.table_number FROM orders o 
        JOIN tables t ON o.table_id = t.id 
        WHERE o.status = 'pending'
    ''').fetchall()
    
    # Get available tables
    available_tables = conn.execute('''
        SELECT * FROM tables WHERE status = 'available'
    ''').fetchall()
    
    conn.close()
    
    return render_template('dashboard.html', 
                         daily_sales=daily_sales['total'] or 0,
                         pending_orders=pending_orders,
                         available_tables=available_tables)

@app.route('/tables')
def tables():
    if not check_session():
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    tables = conn.execute('SELECT * FROM tables ORDER BY table_number').fetchall()
    conn.close()
    
    return render_template('tables.html', tables=tables)

@app.route('/tables/add', methods=['POST'])
def add_table():
    if not check_session():
        return redirect(url_for('login'))
    
    table_number = request.form['table_number']
    capacity = request.form['capacity']
    
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO tables (table_number, capacity) VALUES (?, ?)', 
                    (table_number, capacity))
        conn.commit()
        flash('Table added successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Table number already exists!', 'error')
    conn.close()
    
    return redirect(url_for('tables'))

@app.route('/tables/<int:table_id>/status', methods=['POST'])
def update_table_status(table_id):
    if not check_session():
        return redirect(url_for('login'))
    
    status = request.form['status']
    
    conn = get_db_connection()
    conn.execute('UPDATE tables SET status = ? WHERE id = ?', (status, table_id))
    conn.commit()
    conn.close()
    
    flash('Table status updated!', 'success')
    return redirect(url_for('tables'))

@app.route('/menu')
def menu():
    if not check_session():
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    menu_items = conn.execute('SELECT * FROM menu_items ORDER BY category, name').fetchall()
    conn.close()
    
    return render_template('menu.html', menu_items=menu_items)

@app.route('/menu/add', methods=['POST'])
def add_menu_item():
    if not check_session():
        return redirect(url_for('login'))
    
    name = request.form['name']
    description = request.form['description']
    price = request.form['price']
    category = request.form['category']
    
    conn = get_db_connection()
    conn.execute('INSERT INTO menu_items (name, description, price, category) VALUES (?, ?, ?, ?)', 
                (name, description, price, category))
    conn.commit()
    conn.close()
    
    flash('Menu item added successfully!', 'success')
    return redirect(url_for('menu'))

@app.route('/menu/<int:item_id>/toggle', methods=['POST'])
def toggle_menu_item(item_id):
    if not check_session():
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    item = conn.execute('SELECT available FROM menu_items WHERE id = ?', (item_id,)).fetchone()
    new_status = 0 if item['available'] else 1
    conn.execute('UPDATE menu_items SET available = ? WHERE id = ?', (new_status, item_id))
    conn.commit()
    conn.close()
    
    flash('Menu item status updated!', 'success')
    return redirect(url_for('menu'))

@app.route('/orders')
def orders():
    if not check_session():
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    orders = conn.execute('''
        SELECT o.*, t.table_number, u.username as waiter_name 
        FROM orders o 
        JOIN tables t ON o.table_id = t.id 
        LEFT JOIN users u ON o.waiter_id = u.id 
        ORDER BY o.created_at DESC
    ''').fetchall()
    conn.close()
    
    return render_template('orders.html', orders=orders)

@app.route('/orders/new', methods=['GET', 'POST'])
def new_order():
    if not check_session():
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        table_id = request.form['table_id']
        items = request.form.getlist('items[]')
        quantities = request.form.getlist('quantities[]')
        
        conn = get_db_connection()
        
        # Create order
        order_result = conn.execute('''
            INSERT INTO orders (table_id, waiter_id, status) 
            VALUES (?, ?, 'pending')
        ''', (table_id, session['user_id']))
        order_id = order_result.lastrowid
        
        total_amount = 0
        
        # Add order items
        for i, item_id in enumerate(items):
            if quantities[i] and int(quantities[i]) > 0:
                menu_item = conn.execute('SELECT price FROM menu_items WHERE id = ?', (item_id,)).fetchone()
                quantity = int(quantities[i])
                price = menu_item['price']
                
                conn.execute('''
                    INSERT INTO order_items (order_id, menu_item_id, quantity, price) 
                    VALUES (?, ?, ?, ?)
                ''', (order_id, item_id, quantity, price))
                
                total_amount += price * quantity
        
        # Update order total
        conn.execute('UPDATE orders SET total_amount = ? WHERE id = ?', (total_amount, order_id))
        
        # Update table status to occupied when order is created
        conn.execute('UPDATE tables SET status = ? WHERE id = ?', ('occupied', table_id))
        
        conn.commit()
        conn.close()
        
        flash(f'Order created successfully! Table {table_id} is now occupied.', 'success')
        return redirect(url_for('orders'))
    
    conn = get_db_connection()
    tables = conn.execute('SELECT * FROM tables WHERE status = "available" ORDER BY table_number').fetchall()
    menu_items = conn.execute('SELECT * FROM menu_items WHERE available = 1').fetchall()
    conn.close()
    
    return render_template('new_order.html', tables=tables, menu_items=menu_items)

@app.route('/orders/<int:order_id>/status', methods=['POST'])
def update_order_status(order_id):
    if not check_session():
        return redirect(url_for('login'))
    
    status = request.form['status']
    
    conn = get_db_connection()
    conn.execute('UPDATE orders SET status = ? WHERE id = ?', (status, order_id))
    
    if status == 'completed':
        # Free up the table
        order = conn.execute('SELECT table_id FROM orders WHERE id = ?', (order_id,)).fetchone()
        conn.execute('UPDATE tables SET status = ? WHERE id = ?', ('available', order['table_id']))
    
    conn.commit()
    conn.close()
    
    flash('Order status updated!', 'success')
    return redirect(url_for('orders'))

@app.route('/orders/<int:order_id>')
def view_order(order_id):
    if not check_session():
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    order = conn.execute('''
        SELECT o.*, t.table_number, u.username as waiter_name 
        FROM orders o 
        JOIN tables t ON o.table_id = t.id 
        LEFT JOIN users u ON o.waiter_id = u.id 
        WHERE o.id = ?
    ''', (order_id,)).fetchone()
    
    order_items = conn.execute('''
        SELECT oi.*, mi.name 
        FROM order_items oi 
        JOIN menu_items mi ON oi.menu_item_id = mi.id 
        WHERE oi.order_id = ?
    ''', (order_id,)).fetchall()
    
    conn.close()
    
    return render_template('view_order.html', order=order, order_items=order_items)

@app.route('/billing')
def billing():
    if not check_session():
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    completed_orders = conn.execute('''
        SELECT o.*, t.table_number, u.username as waiter_name 
        FROM orders o 
        JOIN tables t ON o.table_id = t.id 
        LEFT JOIN users u ON o.waiter_id = u.id 
        WHERE o.status = 'completed'
        ORDER BY o.created_at DESC
    ''').fetchall()
    conn.close()
    
    return render_template('billing.html', orders=completed_orders)

@app.route('/inventory')
def inventory():
    if not check_session():
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    inventory_items = conn.execute('SELECT * FROM inventory ORDER BY item_name').fetchall()
    conn.close()
    
    return render_template('inventory.html', inventory_items=inventory_items)

@app.route('/inventory/add', methods=['POST'])
def add_inventory_item():
    if not check_session():
        return redirect(url_for('login'))
    
    item_name = request.form['item_name']
    quantity = request.form['quantity']
    unit = request.form['unit']
    min_quantity = request.form.get('min_quantity', 0)
    
    conn = get_db_connection()
    conn.execute('''
        INSERT INTO inventory (item_name, quantity, unit, min_quantity) 
        VALUES (?, ?, ?, ?)
    ''', (item_name, quantity, unit, min_quantity))
    conn.commit()
    conn.close()
    
    flash('Inventory item added successfully!', 'success')
    return redirect(url_for('inventory'))

@app.route('/inventory/<int:item_id>/update', methods=['POST'])
def update_inventory_item(item_id):
    if not check_session():
        return redirect(url_for('login'))
    
    quantity = request.form['quantity']
    
    conn = get_db_connection()
    conn.execute('UPDATE inventory SET quantity = ?, last_updated = CURRENT_TIMESTAMP WHERE id = ?', 
                (quantity, item_id))
    conn.commit()
    conn.close()
    
    flash('Inventory updated successfully!', 'success')
    return redirect(url_for('inventory'))

@app.route('/feedback')
def feedback():
    if not check_session():
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    feedback_list = conn.execute('SELECT * FROM feedback ORDER BY created_at DESC').fetchall()
    conn.close()
    
    return render_template('feedback.html', feedback_list=feedback_list)

@app.route('/feedback/add', methods=['POST'])
def add_feedback():
    if not check_session():
        return redirect(url_for('login'))
    
    customer_name = request.form['customer_name']
    rating = request.form['rating']
    comment = request.form['comment']
    
    conn = get_db_connection()
    conn.execute('INSERT INTO feedback (customer_name, rating, comment) VALUES (?, ?, ?)', 
                (customer_name, rating, comment))
    conn.commit()
    conn.close()
    
    flash('Feedback submitted successfully!', 'success')
    return redirect(url_for('feedback'))

@app.route('/reports')
def reports():
    if not check_session():
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    # Daily sales for the last 7 days
    daily_sales = conn.execute('''
        SELECT DATE(created_at) as date, SUM(total_amount) as total 
        FROM orders 
        WHERE status = 'completed' AND created_at >= DATE('now', '-7 days')
        GROUP BY DATE(created_at)
        ORDER BY date DESC
    ''').fetchall()
    
    # Top selling items
    top_items = conn.execute('''
        SELECT mi.name, SUM(oi.quantity) as total_quantity, SUM(oi.quantity * oi.price) as total_revenue
        FROM order_items oi
        JOIN menu_items mi ON oi.menu_item_id = mi.id
        JOIN orders o ON oi.order_id = o.id
        WHERE o.status = 'completed'
        GROUP BY mi.id
        ORDER BY total_quantity DESC
        LIMIT 5
    ''').fetchall()
    
    # Low stock items
    low_stock = conn.execute('''
        SELECT * FROM inventory 
        WHERE quantity <= min_quantity
        ORDER BY quantity ASC
    ''').fetchall()
    
    conn.close()
    
    return render_template('reports.html', 
                         daily_sales=daily_sales,
                         top_items=top_items,
                         low_stock=low_stock)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)

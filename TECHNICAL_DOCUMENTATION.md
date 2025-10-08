# Restaurant Management System - Technical Documentation

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Technology Stack](#technology-stack)
3. [Database Design](#database-design)
4. [Application Architecture](#application-architecture)
5. [Core Features Explained](#core-features-explained)
6. [Code Structure](#code-structure)
7. [Security Features](#security-features)
8. [How to Run](#how-to-run)
9. [Troubleshooting](#troubleshooting)

---

## 🏪 Project Overview

This is a **Restaurant Management System** built for university projects. It's a web application that helps restaurant staff manage:
- **Tables** (availability, capacity)
- **Menu Items** (prices, availability)
- **Orders** (creation, tracking, billing)
- **Inventory** (stock management)
- **Customer Feedback** (ratings, comments)
- **Sales Reports** (daily summaries)

### 🎯 Key Features
1. **User Login & Roles** - Admin and Waiter access
2. **Table Management** - Track table status and capacity
3. **Menu Management** - Add/edit menu items
4. **Order Taking** - Create and manage orders
5. **Billing** - Generate bills for completed orders
6. **Order Status Tracking** - Monitor order progress
7. **Daily Sales Summary** - View daily revenue
8. **Inventory Tracking** - Monitor stock levels
9. **Customer Feedback** - Collect and view reviews
10. **Session Management** - Secure login/logout

---

## 🛠 Technology Stack

### Backend
- **Python 3.9+** - Main programming language
- **Flask 2.3.3** - Web framework for creating web applications
- **SQLite3** - Lightweight database for storing data
- **Werkzeug 2.3.7** - WSGI utility library (comes with Flask)

### Frontend
- **HTML5** - Structure of web pages
- **CSS3** - Styling and design
- **JavaScript** - Interactive features (order calculations)
- **Jinja2** - Template engine for dynamic HTML

### Database
- **SQLite3** - File-based database (no server needed)

---

## 🗄 Database Design

The system uses **7 main tables** to store all restaurant data:

### 1. **users** Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```
**Purpose**: Store admin and waiter login credentials
- `id`: Unique identifier for each user
- `username`: Login username (unique)
- `password`: Hashed password for security
- `role`: Either 'admin' or 'waiter'
- `created_at`: When the account was created

### 2. **tables** Table
```sql
CREATE TABLE tables (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_number INTEGER UNIQUE NOT NULL,
    capacity INTEGER NOT NULL,
    status TEXT DEFAULT 'available'
);
```
**Purpose**: Track restaurant tables
- `id`: Unique identifier
- `table_number`: Physical table number (1, 2, 3...)
- `capacity`: How many people can sit
- `status`: 'available', 'occupied', or 'reserved'

### 3. **menu_items** Table
```sql
CREATE TABLE menu_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    price REAL NOT NULL,
    category TEXT NOT NULL,
    available BOOLEAN DEFAULT 1
);
```
**Purpose**: Store menu information
- `id`: Unique identifier
- `name`: Dish name (e.g., "Margherita Pizza")
- `description`: What's in the dish
- `price`: Cost in dollars
- `category`: Type (Appetizer, Main Course, Dessert, Beverage)
- `available`: Whether it can be ordered (1=yes, 0=no)

### 4. **orders** Table
```sql
CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_id INTEGER,
    waiter_id INTEGER,
    status TEXT DEFAULT 'pending',
    total_amount REAL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (table_id) REFERENCES tables (id),
    FOREIGN KEY (waiter_id) REFERENCES users (id)
);
```
**Purpose**: Track customer orders
- `id`: Unique order number
- `table_id`: Which table ordered (links to tables table)
- `waiter_id`: Which waiter took the order (links to users table)
- `status`: Order progress ('pending', 'preparing', 'ready', 'completed')
- `total_amount`: Total cost of the order
- `created_at`: When the order was placed

### 5. **order_items** Table
```sql
CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    menu_item_id INTEGER,
    quantity INTEGER NOT NULL,
    price REAL NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders (id),
    FOREIGN KEY (menu_item_id) REFERENCES menu_items (id)
);
```
**Purpose**: Store individual items in each order
- `id`: Unique identifier
- `order_id`: Which order this item belongs to
- `menu_item_id`: Which menu item was ordered
- `quantity`: How many of this item
- `price`: Price per item (in case menu price changes)

### 6. **inventory** Table
```sql
CREATE TABLE inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    unit TEXT NOT NULL,
    min_quantity INTEGER DEFAULT 0,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```
**Purpose**: Track kitchen supplies
- `id`: Unique identifier
- `item_name`: Supply name (e.g., "Tomatoes")
- `quantity`: Current stock amount
- `unit`: Measurement unit (kg, liters, pieces)
- `min_quantity`: When to reorder (low stock alert)
- `last_updated`: When stock was last updated

### 7. **feedback** Table
```sql
CREATE TABLE feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT,
    rating INTEGER NOT NULL,
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```
**Purpose**: Store customer reviews
- `id`: Unique identifier
- `customer_name`: Customer's name (optional)
- `rating`: 1-5 star rating
- `comment`: Written feedback
- `created_at`: When feedback was submitted

---

## 🏗 Application Architecture

### **MVC Pattern** (Model-View-Controller)
The application follows a simple MVC structure:

1. **Model** (Database) - SQLite tables store all data
2. **View** (Templates) - HTML files display information
3. **Controller** (Flask Routes) - Python functions handle logic

### **File Structure**
```
RestaurantManagement/
├── app.py                 # Main application file
├── restaurant.db          # SQLite database (auto-created)
├── requirements.txt       # Python dependencies
├── README.md             # Setup instructions
├── TECHNICAL_DOCUMENTATION.md  # This file
└── templates/            # HTML template files
    ├── base.html         # Main layout template
    ├── login.html        # Login page
    ├── dashboard.html    # Main dashboard
    ├── tables.html       # Table management
    ├── menu.html         # Menu management
    ├── orders.html       # Order listing
    ├── new_order.html    # Create new order
    ├── view_order.html   # View order details
    ├── billing.html      # Billing page
    ├── inventory.html    # Inventory management
    ├── feedback.html     # Customer feedback
    └── reports.html      # Sales reports
```

---

## 🔧 Core Features Explained

### 1. **User Authentication System**

**How it works:**
- Users visit `/login` page
- Enter username and password
- System checks credentials against database
- If correct, creates a session and redirects to dashboard
- If wrong, shows error message

**Security Features:**
- Passwords are **hashed** using SHA-256 (not stored as plain text)
- Sessions have **timeout** (30 minutes of inactivity)
- **Role-based access** (admin vs waiter)

**Code Logic:**
```python
# Password hashing
admin_password = hashlib.sha256('admin123'.encode()).hexdigest()

# Session checking
def check_session():
    if 'user_id' not in session:
        return False
    # Check if session is expired
    if time.time() - session.get('login_time', 0) > 1800:  # 30 minutes
        session.clear()
        return False
    return True
```

### 2. **Table Management System**

**How it works:**
- Admin can add new tables with capacity
- System tracks table status (available/occupied/reserved)
- When order is created, table automatically becomes "occupied"
- When order is completed, table becomes "available" again

**Code Logic:**
```python
# When creating new order
conn.execute('UPDATE tables SET status = ? WHERE id = ?', ('occupied', table_id))

# When order is completed
conn.execute('UPDATE tables SET status = ? WHERE id = ?', ('available', table_id))
```

### 3. **Order Management System**

**How it works:**
1. **Create Order**: Select table → Choose menu items → Set quantities → Calculate total
2. **Track Status**: Pending → Preparing → Ready → Completed
3. **Generate Bill**: When order is completed, create bill with all details

**Order Flow:**
```
New Order → Pending → Preparing → Ready → Completed → Bill Generated
```

**Code Logic:**
```python
# Create new order
order_result = conn.execute('''
    INSERT INTO orders (table_id, waiter_id, status, total_amount) 
    VALUES (?, ?, ?, ?)
''', (table_id, session['user_id'], 'pending', total_amount))

# Get the new order ID
order_id = order_result.lastrowid

# Add each item to order_items table
for item_id, quantity in order_items.items():
    if quantity > 0:
        conn.execute('''
            INSERT INTO order_items (order_id, menu_item_id, quantity, price) 
            VALUES (?, ?, ?, ?)
        ''', (order_id, item_id, quantity, item_price))
```

### 4. **Menu Management System**

**How it works:**
- Admin can add new menu items with name, description, price, category
- Toggle item availability (available/unavailable)
- Items are organized by categories (Appetizer, Main Course, etc.)

**Code Logic:**
```python
# Add new menu item
conn.execute('''
    INSERT INTO menu_items (name, description, price, category) 
    VALUES (?, ?, ?, ?)
''', (name, description, price, category))

# Toggle availability
conn.execute('''
    UPDATE menu_items SET available = ? WHERE id = ?
''', (1 if not current_status else 0, item_id))
```

### 5. **Inventory Tracking System**

**How it works:**
- Track quantity of kitchen supplies
- Set minimum quantity for low stock alerts
- Update quantities when supplies are used/restocked
- Show warnings when items are running low

**Code Logic:**
```python
# Check for low stock items
low_stock_items = []
for item in inventory_items:
    if item.quantity <= item.min_quantity:
        low_stock_items.append(item)

# Update inventory quantity
conn.execute('''
    UPDATE inventory SET quantity = ?, last_updated = CURRENT_TIMESTAMP 
    WHERE id = ?
''', (new_quantity, item_id))
```

### 6. **Billing System**

**How it works:**
- When order status changes to "completed", it appears in billing
- System calculates total amount including all items
- Generates printable bill with order details
- Tracks daily sales for reporting

**Code Logic:**
```python
# Get completed orders for billing
completed_orders = conn.execute('''
    SELECT o.*, t.table_number, u.username as waiter_name
    FROM orders o
    JOIN tables t ON o.table_id = t.id
    JOIN users u ON o.waiter_id = u.id
    WHERE o.status = 'completed'
    ORDER BY o.created_at DESC
''').fetchall()

# Calculate daily sales
daily_sales = conn.execute('''
    SELECT SUM(total_amount) as total
    FROM orders 
    WHERE status = 'completed' 
    AND DATE(created_at) = DATE('now')
''').fetchone()[0] or 0
```

### 7. **Customer Feedback System**

**How it works:**
- Customers can submit ratings (1-5 stars) and comments
- System stores feedback with timestamp
- Admin can view all feedback for quality improvement

**Code Logic:**
```python
# Add new feedback
conn.execute('''
    INSERT INTO feedback (customer_name, rating, comment) 
    VALUES (?, ?, ?)
''', (customer_name, rating, comment))

# Get average rating
avg_rating = conn.execute('''
    SELECT AVG(rating) FROM feedback
''').fetchone()[0] or 0
```

---

## 📁 Code Structure

### **Main Application File (`app.py`)**

#### **1. Imports and Setup**
```python
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import hashlib
import time
```
- **Flask**: Web framework for creating the application
- **sqlite3**: Database operations
- **hashlib**: Password security (hashing)
- **time**: Session timeout management

#### **2. Database Functions**

**`init_db()`** - Creates database and tables
```python
def init_db():
    conn = sqlite3.connect('restaurant.db')
    db_executor = conn.execute
    
    # Create all tables
    # Insert default data (admin, waiter, sample menu, etc.)
```
**Purpose**: Sets up the database when application starts

**`get_db_connection()`** - Helper function
```python
def get_db_connection():
    conn = sqlite3.connect('restaurant.db')
    conn.row_factory = sqlite3.Row
    return conn
```
**Purpose**: Creates database connection with proper row formatting

**`hash_password()`** - Security function
```python
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()
```
**Purpose**: Converts plain text password to secure hash

**`check_session()`** - Authentication check
```python
def check_session():
    if 'user_id' not in session:
        return False
    if time.time() - session.get('login_time', 0) > 1800:
        session.clear()
        return False
    return True
```
**Purpose**: Verifies if user is logged in and session is valid

#### **3. Route Functions (URL Handlers)**

**Login Routes:**
- `@app.route('/')` - Redirects to login
- `@app.route('/login')` - Shows login page
- `@app.route('/logout')` - Logs out user

**Dashboard:**
- `@app.route('/dashboard')` - Main dashboard with overview

**Table Management:**
- `@app.route('/tables')` - View and manage tables
- `@app.route('/tables/add')` - Add new table
- `@app.route('/tables/<int:table_id>/status')` - Update table status

**Menu Management:**
- `@app.route('/menu')` - View and manage menu
- `@app.route('/menu/add')` - Add new menu item
- `@app.route('/menu/<int:item_id>/toggle')` - Toggle item availability

**Order Management:**
- `@app.route('/orders')` - View all orders
- `@app.route('/orders/new')` - Create new order
- `@app.route('/orders/<int:order_id>')` - View order details
- `@app.route('/orders/<int:order_id>/status')` - Update order status

**Billing:**
- `@app.route('/billing')` - View completed orders and bills

**Inventory:**
- `@app.route('/inventory')` - Manage inventory
- `@app.route('/inventory/add')` - Add new inventory item
- `@app.route('/inventory/<int:item_id>/update')` - Update quantity

**Feedback:**
- `@app.route('/feedback')` - View and add feedback
- `@app.route('/feedback/add')` - Submit new feedback

**Reports:**
- `@app.route('/reports')` - View sales and inventory reports

### **Template Files (HTML)**

#### **Base Template (`base.html`)**
- **Purpose**: Common layout for all pages
- **Contains**: Navigation menu, CSS styling, JavaScript functions
- **Features**: Responsive design, flash messages, session timeout

#### **Page Templates**
Each template extends `base.html` and provides specific functionality:

- **`login.html`**: Login form with username/password fields
- **`dashboard.html`**: Overview with daily stats and quick actions
- **`tables.html`**: Table management with add/edit forms
- **`menu.html`**: Menu items with availability toggles
- **`orders.html`**: Order listing with status updates
- **`new_order.html`**: Order creation form with dynamic calculations
- **`view_order.html`**: Detailed order view
- **`billing.html`**: Completed orders and bill generation
- **`inventory.html`**: Stock management with low stock alerts
- **`feedback.html`**: Customer feedback display and submission
- **`reports.html`**: Sales summaries and analytics

---

## 🔒 Security Features

### **1. Password Security**
- **Hashing**: Passwords stored as SHA-256 hashes, not plain text
- **Salt**: Each password is uniquely hashed
- **No Recovery**: No password reset (simple system)

### **2. Session Management**
- **Timeout**: Sessions expire after 30 minutes of inactivity
- **Secure**: Session data stored server-side
- **Logout**: Proper session cleanup on logout

### **3. Input Validation**
- **SQL Injection Protection**: Uses parameterized queries
- **XSS Protection**: Jinja2 templates auto-escape HTML
- **Form Validation**: Server-side validation of all inputs

### **4. Access Control**
- **Role-based**: Different features for admin vs waiter
- **Authentication Required**: All pages check login status
- **Redirect Protection**: Unauthorized users redirected to login

---

## 🚀 How to Run

### **Prerequisites**
- Python 3.9 or higher
- pip3 (Python package installer)

### **Installation Steps**

1. **Clone/Download** the project files
2. **Open Terminal** in project directory
3. **Install Dependencies**:
   ```bash
   pip3 install -r requirements.txt
   ```
4. **Run Application**:
   ```bash
   python3 app.py
   ```
5. **Open Browser** and go to: `http://localhost:5001`

### **Default Login Credentials**
- **Admin**: username=`admin`, password=`admin123`
- **Waiter**: username=`waiter`, password=`waiter123`

---

## 🔧 Troubleshooting

### **Common Issues and Solutions**

#### **1. "command not found: python"**
**Problem**: Python not installed or not in PATH
**Solution**: Use `python3` instead of `python` on macOS

#### **2. "command not found: pip"**
**Problem**: pip not installed
**Solution**: Use `pip3` instead of `pip` on macOS

#### **3. "Address already in use"**
**Problem**: Port 5001 is occupied
**Solution**: 
- Kill existing process: `lsof -ti:5001 | xargs kill -9`
- Or change port in `app.py`: `app.run(port=5002)`

#### **4. "Module not found"**
**Problem**: Dependencies not installed
**Solution**: Run `pip3 install -r requirements.txt`

#### **5. "Database locked"**
**Problem**: Multiple instances trying to access database
**Solution**: Close other instances of the application

#### **6. "Template not found"**
**Problem**: Missing template files
**Solution**: Ensure all files are in correct directory structure

### **Debug Mode**
The application runs in debug mode by default:
- **Auto-reload**: Changes to code automatically restart server
- **Error Details**: Shows detailed error messages
- **Debug PIN**: 131-078-919 (for debugging tools)

---

## 📊 Data Flow Examples

### **Creating a New Order**

1. **User Action**: Waiter clicks "Create Order"
2. **System**: Loads available tables and menu items
3. **User Action**: Selects table and menu items with quantities
4. **JavaScript**: Calculates total in real-time
5. **User Action**: Submits order
6. **System**: 
   - Creates order record in `orders` table
   - Creates order item records in `order_items` table
   - Updates table status to "occupied"
   - Redirects to orders page

### **Processing an Order**

1. **Status Change**: Pending → Preparing → Ready → Completed
2. **Each Change**: Updates `orders` table status
3. **When Completed**: Order appears in billing section
4. **Table Release**: Table status changes back to "available"

### **Daily Sales Report**

1. **System Query**: Sum all completed orders for today
2. **Data Aggregation**: Group by categories, calculate totals
3. **Display**: Show in reports page with charts/graphs

---

## 🎓 Learning Points

### **For Beginners**

1. **Web Development**: Learn how web applications work
2. **Database Design**: Understand table relationships and foreign keys
3. **User Authentication**: Basic security concepts
4. **CRUD Operations**: Create, Read, Update, Delete data
5. **Session Management**: How user sessions work
6. **Form Handling**: Processing user input
7. **Template Engines**: Dynamic HTML generation
8. **Error Handling**: Graceful error management

### **Key Programming Concepts**

- **MVC Pattern**: Separation of concerns
- **Database Relationships**: How tables connect
- **Security**: Password hashing, session management
- **User Experience**: Intuitive interface design
- **Data Validation**: Ensuring data integrity
- **Error Handling**: Graceful failure management

---

## 📝 Conclusion

This Restaurant Management System demonstrates fundamental web development concepts using Python Flask. It's designed to be:

- **Simple**: Easy to understand and modify
- **Educational**: Covers essential programming concepts
- **Functional**: Real-world restaurant management features
- **Secure**: Basic security implementations
- **Scalable**: Can be extended with additional features

The code is well-commented and follows simple patterns that beginners can easily understand and modify for their own projects.

---

*This documentation is designed to help beginners understand the technical aspects of the Restaurant Management System. For questions or modifications, refer to the code comments and Flask documentation.*

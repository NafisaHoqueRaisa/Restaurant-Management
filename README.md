# Restaurant Management System

A simple web-based restaurant management system built with Python Flask for university projects.

## Features

### ✅ User Login & Roles
- **Admin User**: Full access to all features
- **Waiter User**: Limited access for order management
- Session management with automatic timeout (2 hours)

### ✅ Table Management
- Add new tables with capacity
- Update table status (Available, Occupied, Reserved, Maintenance)
- Real-time table availability tracking

### ✅ Menu Management
- Add/edit menu items with categories
- Set prices and descriptions
- Enable/disable menu items
- Categorize items (Appetizer, Main Course, Dessert, Beverage, Side Dish)

### ✅ Order Taking
- Create new orders for available tables
- Select multiple menu items with quantities
- Automatic total calculation
- Order status tracking (Pending → Preparing → Ready → Completed)

### ✅ Billing
- View completed orders
- Generate printable bills
- Sales summary and analytics
- Revenue tracking

### ✅ Order Status Tracking
- Real-time order status updates
- Visual status indicators
- Order history and details

### ✅ Daily Sales Summary
- Daily sales reports
- Weekly analytics
- Revenue trends
- Performance metrics

### ✅ Inventory Tracking
- Add inventory items with units
- Set minimum stock levels
- Low stock alerts
- Stock level updates

### ✅ Customer Feedback
- Collect customer ratings (1-5 stars)
- Customer comments and reviews
- Feedback analytics and statistics
- Rating distribution charts

### ✅ Logout & Session Timeout
- Secure logout functionality
- Automatic session timeout after 2 hours of inactivity
- Session management

## Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Installation Steps

1. **Clone or download the project files**

2. **Install dependencies:**
   ```bash
   pip3 install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python3 app.py
   ```

4. **Access the application:**
   - Open your web browser
   - Go to: `http://localhost:5001`

## Default Login Credentials

### Admin User
- **Username:** `admin`
- **Password:** `admin123`
- **Access:** Full system access

### Waiter User
- **Username:** `waiter`
- **Password:** `waiter123`
- **Access:** Order management and basic features

## Database

The system uses SQLite database (`restaurant.db`) which is automatically created when you first run the application. The database includes:

- **Sample Data:**
  - 10 tables (Table 1-10)
  - 6 menu items (Pizza, Burger, Salad, etc.)
  - 6 inventory items (Tomatoes, Chicken, etc.)

## System Architecture

### Backend
- **Framework:** Flask (Python)
- **Database:** SQLite
- **Authentication:** Session-based with password hashing

### Frontend
- **HTML5** with embedded CSS
- **Jinja2** templating engine
- **Responsive design** for different screen sizes

### Database Schema
- **Users:** User accounts and roles
- **Tables:** Restaurant table management
- **Menu Items:** Food and beverage items
- **Orders:** Order tracking and management
- **Order Items:** Individual items in orders
- **Inventory:** Stock management
- **Feedback:** Customer reviews and ratings

## Usage Guide

### For Waiters
1. **Login** with waiter credentials
2. **Create Orders:**
   - Go to "Orders" → "Create New Order"
   - Select an available table
   - Choose menu items and quantities
   - Submit the order
3. **Track Orders:**
   - Monitor order status in "Orders" section
   - Update status as orders progress
4. **Manage Tables:**
   - Check table availability
   - Update table status as needed

### For Admins
1. **Login** with admin credentials
2. **Manage Menu:**
   - Add/edit menu items
   - Set prices and categories
   - Enable/disable items
3. **Monitor Operations:**
   - View dashboard for overview
   - Check daily sales reports
   - Monitor inventory levels
4. **Generate Reports:**
   - Sales analytics
   - Inventory reports
   - Customer feedback analysis

## Features in Detail

### Dashboard
- Daily sales overview
- Pending orders count
- Available tables display
- Quick action buttons

### Table Management
- Visual table status indicators
- Add new tables with custom capacity
- Update table status in real-time
- Table availability tracking

### Menu Management
- Categorized menu items
- Price and description management
- Availability toggle
- Menu item statistics

### Order Management
- Multi-step order process
- Real-time status updates
- Order history and details
- Automatic total calculation

### Inventory System
- Stock level tracking
- Low stock alerts
- Unit management (kg, l, pcs, etc.)
- Inventory analytics

### Customer Feedback
- Star rating system (1-5)
- Customer comments
- Feedback analytics
- Rating distribution charts

### Reporting
- Daily sales reports
- Top-selling items
- Inventory alerts
- Business insights

## Security Features

- **Password Hashing:** SHA-256 encryption
- **Session Management:** Secure session handling
- **Session Timeout:** Automatic logout after inactivity
- **Input Validation:** Form validation and sanitization

## Browser Compatibility

- Chrome (recommended)
- Firefox
- Safari
- Edge

## Troubleshooting

### Common Issues

1. **Port already in use:**
   - Change port in `app.py` line: `app.run(debug=True, host='0.0.0.0', port=5001)`

2. **Database errors:**
   - Delete `restaurant.db` file and restart the application

3. **Login issues:**
   - Use the default credentials provided above
   - Check if the database file exists

### Error Messages

- **"Table number already exists":** Choose a different table number
- **"Invalid username or password":** Check credentials or restart the app
- **"No available tables":** Add more tables or free up occupied ones


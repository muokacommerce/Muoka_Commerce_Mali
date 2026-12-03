from fpdf import FPDF
from flask import make_response
from io import BytesIO
from PIL import Image
from flask import Flask, render_template, request, redirect, session, url_for, send_from_directory, Response, flash
import sqlite3
from datetime import datetime
import os
from werkzeug.utils import secure_filename
import smtplib
from email.mime.text import MIMEText
from cinetpay import Client, Config, Credential, Currencies, Languages, Channels, Order, Customer
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'a-fallback-key-for-local')


# Initialize CinetPay Client
cinetpay_config = Config(
    currencies=Currencies.XOF,
    languages=Languages.FR,
    channels=Channels.ALL, # Allows Orange Money, Moov, etc.
    lock_phone_number=True,
    raise_on_error=False,
    credentials=Credential(
        apikey=os.environ.get('CINETPAY_APIKEY'),
        site_id=os.environ.get('CINETPAY_SITE_ID')
    )
)
cinetpay_client = Client(configs=cinetpay_config)

# --- CLOUD STORAGE LOGIC ---
DATA_DIR = os.environ.get('DATA_DIR', os.getcwd())
os.makedirs(DATA_DIR, exist_ok=True)

app.config['UPLOAD_FOLDER'] = os.path.join(DATA_DIR, 'uploads')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

try:
    os.chmod(app.config['UPLOAD_FOLDER'], 0o755)
except:
    pass

# --- DATABASE SETUP ---
def get_db_connection():
    db_path = os.path.join(DATA_DIR, 'database.db')
    conn = sqlite3.connect(db_path)
    return conn

def init_db():
    conn = get_db_connection()
    # Create tables if they don't exist
    conn.execute('CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, message TEXT, timestamp DATETIME)')
    conn.execute('CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, content TEXT, timestamp DATETIME, image TEXT)')
    conn.execute('CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, description TEXT, price REAL, image TEXT, stock INTEGER DEFAULT 10)')
    conn.execute('CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT, address TEXT, total REAL, timestamp DATETIME, status TEXT DEFAULT "Pending", shipping REAL DEFAULT 0.0, user_id INTEGER, shipping_zone TEXT)')
    conn.execute('CREATE TABLE IF NOT EXISTS order_items (id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER, product_id INTEGER, quantity INTEGER, price REAL)')
    conn.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT UNIQUE, password TEXT)')
    conn.execute('CREATE TABLE IF NOT EXISTS coupons (id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE, discount_percentage REAL, active INTEGER DEFAULT 1)')
    conn.execute('CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER, name TEXT, rating INTEGER, comment TEXT, timestamp DATETIME)')
    conn.execute('CREATE TABLE IF NOT EXISTS subscribers (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE, timestamp DATETIME)')
    conn.execute('CREATE TABLE IF NOT EXISTS product_images (id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER, image_filename TEXT)')
    # Database Migrations (Safely checks if column exists before adding)
    migrations = [
        'ALTER TABLE orders ADD COLUMN status TEXT DEFAULT "Pending"',
        'ALTER TABLE products ADD COLUMN stock INTEGER DEFAULT 10',
        'ALTER TABLE orders ADD COLUMN shipping REAL DEFAULT 0.0',
        'ALTER TABLE orders ADD COLUMN user_id INTEGER',
        'ALTER TABLE orders ADD COLUMN shipping_zone TEXT',
        'ALTER TABLE orders ADD COLUMN tracking_number TEXT',
        'ALTER TABLE products ADD COLUMN category TEXT DEFAULT "General"',
        'ALTER TABLE products ADD COLUMN original_price REAL',
        'ALTER TABLE orders ADD COLUMN phone TEXT',
        'ALTER TABLE users ADD COLUMN address TEXT',
    ]
    for sql in migrations:
        try:
            conn.execute(sql)
        except sqlite3.OperationalError:
            pass
        # Create a default 10% off coupon if it doesn't exist
        try:
           conn.execute('INSERT INTO coupons (code, discount_percentage) VALUES ("WELCOME10", 10.0)')
        except sqlite3.IntegrityError:
           pass # It already exists    
    conn.commit()
    conn.close()

init_db()

# --- EMAIL HELPER ---
def send_email(to_email, subject, body):
    sender_email = "muoka@muokacommercebiz.com" 
    app_password = os.environ.get('EMAIL_PASSWORD', '') 
    
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = to_email
    
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, app_password)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Email failed: {e}")
        return False
def optimize_and_save_image(file):
    if not file or file.filename == '':
        return None
        
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    try:
        # Open the image using Pillow
        img = Image.open(file)
        
        # If the image has transparency (like a PNG logo), put a white background behind it
        if img.mode in ("RGBA", "P"):
            background = Image.new("RGB", img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3])
            img = background
            
        # Resize the image to a maximum of 1000x1000 pixels
        img.thumbnail((1000, 1000))
        
        # Save it as a .jpg to save space
        base_name = os.path.splitext(filename)[0]
        new_filename = base_name + ".jpg"
        new_filepath = os.path.join(app.config['UPLOAD_FOLDER'], new_filename)
        
        img.save(new_filepath, "JPEG", quality=85, optimize=True)
        return new_filename
        
    except Exception as e:
        print(f"Image optimization failed: {e}")
        # If it fails, fall back to saving the original file
        file.seek(0)
        file.save(filepath)
        return filename
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# --- GUESTBOOK ROUTES ---
@app.route('/', methods=['GET', 'POST'])
def home():
    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form['name']
        message = request.form['message']
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn.execute('INSERT INTO messages (name, message, timestamp) VALUES (?, ?, ?)', (name, message, now))
        conn.commit()
        conn.close()
        return redirect('/')
    
    page = request.args.get('page', 1, type=int)
    per_page = 5
    offset = (page - 1) * per_page
    
    cursor = conn.execute('SELECT * FROM messages ORDER BY id DESC LIMIT ? OFFSET ?', (per_page, offset))
    messages = cursor.fetchall()
    
    total_messages = conn.execute('SELECT COUNT(*) FROM messages').fetchone()[0]
    has_next = (offset + per_page) < total_messages
    has_prev = page > 1
    
    # --- NEW: Fetch the 4 newest products for the homepage ---
    featured_products = conn.execute('SELECT * FROM products ORDER BY id DESC LIMIT 4').fetchall()
    
    conn.close()
    # Pass featured_products to the template
    return render_template('index.html', messages=messages, page=page, has_next=has_next, has_prev=has_prev, featured_products=featured_products)

@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM messages WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect('/')

# --- BLOG ROUTES ---
@app.route('/blog')
def blog():
    conn = get_db_connection()
    search_query = request.args.get('search', '')
    
    if search_query:
        search_term = f"%{search_query}%"
        cursor = conn.execute('SELECT * FROM posts WHERE title LIKE ? OR content LIKE ? ORDER BY id DESC', (search_term, search_term))
    else:
        cursor = conn.execute('SELECT * FROM posts ORDER BY id DESC')
        
    posts = cursor.fetchall()
    conn.close()
    return render_template('blog.html', posts=posts, search_query=search_query)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Get the password from Render's environment variables, with a fallback
        admin_password = os.environ.get('ADMIN_PASSWORD', 'MuokaCommercePro1!')
        
        # Check if the entered password matches
        if request.form['password'] == admin_password:
            session['logged_in'] = True
            return redirect('/blog')
            
    return render_template('login.html')
@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect('/blog')

@app.route('/new_post', methods=['GET', 'POST'])
def new_post():
    if not session.get('logged_in'):
        return redirect('/login')
        
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            image_filename = optimize_and_save_image(file)

        conn = get_db_connection()
        conn.execute('INSERT INTO posts (title, content, timestamp, image) VALUES (?, ?, ?, ?)', 
                     (title, content, now, image_filename))
        conn.commit()
        conn.close()
        return redirect('/blog')
    return render_template('new_post.html')

@app.route('/edit_post/<int:id>', methods=['GET', 'POST'])
def edit_post(id):
    if not session.get('logged_in'):
        return redirect('/login')
        
    conn = get_db_connection()
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        if 'image' in request.files:
            file = request.files['image']
            if file.filename != '':
                filename = optimize_and_save_image(file)
                conn.execute('UPDATE posts SET title = ?, content = ?, image = ? WHERE id = ?', (title, content, filename, id))        
            else:
                conn.execute('UPDATE posts SET title = ?, content = ? WHERE id = ?', (title, content, id))
                
        conn.commit()
        conn.close()
        return redirect('/blog')
        
    post = conn.execute('SELECT * FROM posts WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('edit_post.html', post=post)

@app.route('/delete_post/<int:id>')
def delete_post(id):
    if not session.get('logged_in'):
        return redirect('/login')
    conn = get_db_connection()
    conn.execute('DELETE FROM posts WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect('/blog')

# --- SHOP & CART ROUTES ---
@app.route('/shop')
def shop():
    conn = get_db_connection()
    
    # Get filters from URL
    selected_category = request.args.get('category', '')
    search_query = request.args.get('search', '')
    
    # Get all unique categories for the filter buttons
    categories_raw = conn.execute('SELECT DISTINCT category FROM products').fetchall()
    categories = [row[0] for row in categories_raw if row[0]]
    
    # Build the SQL query dynamically
    query = "SELECT * FROM products WHERE 1=1"
    params = []
    
    if selected_category:
        query += " AND category = ?"
        params.append(selected_category)
        
    if search_query:
        query += " AND (name LIKE ? OR description LIKE ?)"
        search_term = f"%{search_query}%"
        params.append(search_term)
        params.append(search_term)
        
    query += " ORDER BY id DESC"
    
    # Execute the dynamic query
    products = conn.execute(query, tuple(params)).fetchall()
    conn.close()
    
    return render_template('shop.html', products=products, categories=categories, 
                           selected_category=selected_category, search_query=search_query)

@app.route('/add_product', methods=['GET', 'POST'])
def add_product():
    if not session.get('logged_in'):
        return redirect('/login')
        
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = request.form['price']
        original_price = request.form.get('original_price')
        if original_price == '': original_price = None # Handle empty inputs
        stock = request.form.get('stock', 10)
        category = request.form.get('category', 'General')
        
        # Handle Multiple Images
        files = request.files.getlist('image')
        saved_images = []
        
        for file in files:
            if file and file.filename != '':
                optimized_name = optimize_and_save_image(file)
                if optimized_name:
                    saved_images.append(optimized_name)
                    
        # The first image becomes the primary image for the shop page
        primary_image = saved_images[0] if saved_images else None
        
        conn = get_db_connection()
        cursor = conn.execute('INSERT INTO products (name, description, price, image, stock, category, original_price) VALUES (?, ?, ?, ?, ?, ?, ?)', 
             (name, description, price, primary_image, stock, category, original_price))
                     
        product_id = cursor.lastrowid # Get the ID of the new product
        
        # Save all images to the product_images table
        for img in saved_images:
            conn.execute('INSERT INTO product_images (product_id, image_filename) VALUES (?, ?)', (product_id, img))
            
        conn.commit()
        conn.close()
        return redirect('/shop')
        
    return render_template('add_product.html')
@app.route('/delete_product/<int:id>')
def delete_product(id):
    if not session.get('logged_in'):
        return redirect('/login')
        
    conn = get_db_connection()
    # Delete the product from the main table
    conn.execute('DELETE FROM products WHERE id = ?', (id,))
    # Delete any extra images associated with this product
    conn.execute('DELETE FROM product_images WHERE product_id = ?', (id,))
    conn.commit()
    conn.close()
    
    return redirect('/shop')

@app.route('/product/<int:id>', methods=['GET', 'POST'])
def product_detail(id):
    conn = get_db_connection()
    
    if request.method == 'POST':
        # Handle new review submission
        name = request.form['name']
        rating = request.form['rating']
        comment = request.form['comment']
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        conn.execute('INSERT INTO reviews (product_id, name, rating, comment, timestamp) VALUES (?, ?, ?, ?, ?)', 
                     (id, name, rating, comment, now))
        conn.commit()
        conn.close()
        return redirect(f'/product/{id}')
        
    # 1. Fetch product
    product = conn.execute('SELECT * FROM products WHERE id = ?', (id,)).fetchone()
    
    # 2. Check if product exists BEFORE accessing its columns
    if not product:
        conn.close()
        return "Product not found", 404
        
    # 3. Fetch all images for this product
    images = conn.execute('SELECT image_filename FROM product_images WHERE product_id = ?', (id,)).fetchall()
    image_list = [img[0] for img in images]
    
    # 4. Fallback for older products that only have the primary image
    if not image_list and product[4]:
        image_list = [product[4]]
        
    # 5. Fetch reviews
    reviews = conn.execute('SELECT * FROM reviews WHERE product_id = ? ORDER BY id DESC', (id,)).fetchall()

    # Fetch related products (same category, excluding current product)
    related_products = conn.execute(
        'SELECT * FROM products WHERE category = ? AND id != ? ORDER BY RANDOM() LIMIT 3', 
        (product[6], id)
    ).fetchall()

    # 6. Calculate average rating
    avg_rating = conn.execute('SELECT AVG(rating) FROM reviews WHERE product_id = ?', (id,)).fetchone()[0]
    
    conn.close()
    
    return render_template('product_detail.html', product=product, reviews=reviews, avg_rating=avg_rating, image_list=image_list, related_products=related_products)
    

@app.route('/add_to_cart/<int:id>')
def add_to_cart(id):
    cart = session.get('cart', {})
    product_id = str(id)
    if product_id in cart:
        cart[product_id] += 1
    else:
        cart[product_id] = 1
    session['cart'] = cart
    session.modified = True
    return redirect('/shop')

@app.route('/cart')
def view_cart():
    cart = session.get('cart', {})
    cart_items = []
    subtotal = 0.0
    
    if cart:
        conn = get_db_connection()
        for product_id, quantity in cart.items():
            product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
            if product:
                item_total = product[3] * quantity
                subtotal += item_total
                cart_items.append({
                    'id': product[0], 'name': product[1], 'price': product[3], 
                    'image': product[4], 'quantity': quantity, 'item_total': item_total
                })
        conn.close()
        
    # Apply Discount
    discount_amount = 0.0
    if session.get('discount_percentage'):
        discount_amount = subtotal * (session['discount_percentage'] / 100)
        
    total_price = subtotal - discount_amount
        
    return render_template('cart.html', cart_items=cart_items, subtotal=subtotal, discount_amount=discount_amount, total_price=total_price)
@app.route('/remove_from_cart/<int:id>')
def remove_from_cart(id):
    cart = session.get('cart', {})
    product_id = str(id)
    if product_id in cart:
        del cart[product_id]
        session['cart'] = cart
        session.modified = True
    return redirect('/cart')

# --- WISHLIST ROUTES ---
@app.route('/add_to_wishlist/<int:id>')
def add_to_wishlist(id):
    wishlist = session.get('wishlist', [])
    if id not in wishlist:
        wishlist.append(id)
        session['wishlist'] = wishlist
        flash('Item added to your Wishlist!', 'success')
    else:
        flash('Item is already in your Wishlist.', 'info')
    return redirect(request.referrer or '/shop')

@app.route('/wishlist')
def view_wishlist():
    wishlist = session.get('wishlist', [])
    products = []
    
    if wishlist:
        conn = get_db_connection()
        # Create a dynamic query to fetch all items in the wishlist
        placeholders = ','.join('?' * len(wishlist))
        query = f'SELECT * FROM products WHERE id IN ({placeholders})'
        products = conn.execute(query, tuple(wishlist)).fetchall()
        conn.close()
        
    return render_template('wishlist.html', products=products)

@app.route('/remove_from_wishlist/<int:id>')
def remove_from_wishlist(id):
    wishlist = session.get('wishlist', [])
    if id in wishlist:
        wishlist.remove(id)
        session['wishlist'] = wishlist
        flash('Item removed from Wishlist.', 'info')
    return redirect('/wishlist')

@app.route('/apply_coupon', methods=['POST'])
def apply_coupon():
    code = request.form['coupon_code'].strip().upper()
    conn = get_db_connection()
    coupon = conn.execute('SELECT * FROM coupons WHERE code = ? AND active = 1', (code,)).fetchone()
    conn.close()
    
    if coupon:
        session['coupon_code'] = coupon[1]
        session['discount_percentage'] = coupon[2]
    else:
        pass # You can add an error message here if you want
        
    return redirect('/cart')

@app.route('/remove_coupon')
def remove_coupon():
    session.pop('coupon_code', None)
    session.pop('discount_percentage', None)
    return redirect('/cart')

# --- CHECKOUT & STRIPE ROUTES ---
@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    cart = session.get('cart', {})
    if not cart:
        return redirect('/shop') 
        
    conn = get_db_connection()
    cart_items = []
    total_price = 0.0
    
    for product_id, quantity in cart.items():
        product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
        if product:
            item_total = product[3] * quantity
            total_price += item_total
            cart_items.append({
                'id': product[0], 'name': product[1], 'price': product[3], 
                'quantity': quantity, 'item_total': item_total
            })

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        address = request.form['address']
        phone = request.form['phone']  # <-- ADD THIS LINE
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        shipping_zone = request.form.get('shipping_zone', '2000')
        shipping_cost = float(shipping_zone)
        grand_total = total_price + shipping_cost
        
        user_id = None
        if 'customer_id' in session:
            user = conn.execute('SELECT id FROM users WHERE email = ?', (session['customer_id'],)).fetchone()
            if user:
                user_id = user[0]
                
        try:
            cursor = conn.execute('INSERT INTO orders (name, email, address, phone, total, timestamp, status, shipping, user_id, shipping_zone) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', 
                       (name, email, address, phone, grand_total, now, 'Pending', shipping_cost, user_id, shipping_zone))
            order_id = cursor.lastrowid 
            
            for item in cart_items:
                conn.execute('INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?, ?, ?, ?)', 
                             (order_id, item['id'], item['quantity'], item['price']))
            conn.commit()
            conn.close()


        # 2. INITIALIZE CINETPAY
        # (Make sure you have imported the cinetpay library and initialized the client at the top of app.py)
        cp_order = Order(
            id=str(order_id), # Unique transaction ID
            amount=int(grand_total), # CinetPay XOF uses whole numbers (no decimals)
            currency=Currencies.XOF,
            description=f"Commande #{order_id} - Muoka Commerce SARL",
            notify_url=url_for('cinetpay_webhook', _external=True),
            return_url=url_for('checkout_success', _external=True) + f'?order_id={order_id}',
            customer=Customer(
                customer_id=str(user_id) if user_id else "guest",
                customer_email=email,
                customer_phone_number=phone,
                customer_name=name,
                customer_surname="Client" 
            )
        )

        # 3. CREATE SESSION AND REDIRECT
        response = cinetpay_client.initialize_transaction(cp_order)
        
        # Redirect the customer to the CinetPay payment page
        return redirect(response['data']['payment_url'])
        
    except Exception as e:
        # If anything fails, catch the error
        try:
            conn.close() # Ensure connection is closed if it failed before commit
        except:
            pass
        print(f"CHECKOUT ERROR: {str(e)}")
        return f"An error occurred: {str(e)}", 500
            # Apply discount multiplier if coupon exists
            discount_multiplier = 1.0
            if session.get('discount_percentage'):
                discount_multiplier = 1.0 - (session['discount_percentage'] / 100.0)

            line_items = []
            for item in cart_items:
                discounted_price = item['price'] * discount_multiplier
                line_items.append({
                    'price_data': {
                        'currency': 'xof',
                        'product_data': {'name': item['name']},
                        'unit_amount': int(discounted_price ),
                    },
                    'quantity': item['quantity'],
                })

            line_items.append({
                'price_data': {
                    'currency': 'xof',
                    'product_data': {'name': f'Shipping ({shipping_zone})'},
                    'unit_amount': int(shipping_cost ),
                },
                'quantity': 1,
            })

            checkout_session = stripe.checkout.Session.create(
                line_items=line_items,
                mode='payment',
                success_url=url_for('checkout_success', _external=True) + f'?order_id={order_id}',
                cancel_url=url_for('checkout_cancel', _external=True),
            )
            return redirect(checkout_session.url, code=303)

        except Exception as e:
            conn.close()
            print(f"CHECKOUT DATABASE ERROR: {str(e)}")
            return f"An error occurred: {str(e)}", 500

    # --- GET REQUEST LOGIC (Must be outside the POST block!) ---
    # Fetch user details to pre-fill form
    user_details = None
    if 'customer_id' in session:
        user_details = conn.execute('SELECT name, phone, address FROM users WHERE email = ?', (session['customer_id'],)).fetchone()

    conn.close()
    return render_template('checkout.html', cart_items=cart_items, total_price=total_price, user_details=user_details)    

@app.route('/checkout/success')
def checkout_success():
    order_id = request.args.get('order_id')
    
    if order_id:
        conn = get_db_connection()
        conn.execute('UPDATE orders SET status = "Paid" WHERE id = ?', (order_id,))
        
        items_for_stock = conn.execute('SELECT product_id, quantity FROM order_items WHERE order_id = ?', (order_id,)).fetchall()
        for item in items_for_stock:
            product_id = item[0]
            quantity_bought = item[1]
            
            conn.execute('UPDATE products SET stock = stock - ? WHERE id = ?', (quantity_bought, product_id))
            
            updated_product = conn.execute('SELECT name, stock FROM products WHERE id = ?', (product_id,)).fetchone()
            if updated_product and updated_product[1] <= 5:
                product_name = updated_product[0]
                new_stock = updated_product[1]
                alert_body = f"LOW STOCK WARNING\n\nProduct: {product_name}\nRemaining Stock: {new_stock}\n\nPlease restock this item."
                send_email("muoka@muokacommercebiz.com", f"Low Stock Alert: {product_name}", alert_body)
                
        conn.commit()
        
        order = conn.execute('SELECT * FROM orders WHERE id = ?', (order_id,)).fetchone()
        items = conn.execute('SELECT * FROM order_items WHERE order_id = ?', (order_id,)).fetchall()
        
        email_body = f"Hello {order[1]},\n\nThank you for your order! Here is your receipt:\n\n"
        for item in items:
            product = conn.execute('SELECT name FROM products WHERE id = ?', (item[2],)).fetchone()
            product_name = product[0] if product else "Product"
            email_body += f"- {item[3]}x {product_name}: ${item[4] * item[3]:.2f}\n"
            
        # (Add this just before send_email)
        # Calculate Totals first
        email_body += f"\nSubtotal: ${order[4] - order[7]:.2f}\nShipping: ${order[7]:.2f}\nTotal: ${order[4]:.2f}\n"

        # Then add the PDF link and closing message at the bottom
        email_body += f"\nYou can download your PDF invoice here: https://muokacommercebiz.com/invoice/{order_id}"
        email_body += f"\n\nWe will email you tracking information soon.\nThank you for shopping with Muoka Commerce!"
        
        conn.close()
        send_email(order[2], f"Your Muoka Commerce Receipt (Order #{order_id})", email_body)
        
    session.pop('cart', None)
    session.pop('coupon_code', None)
    session.pop('discount_percentage', None)
    return render_template('success.html', name="Valued Customer")

@app.route('/checkout/cancel')
def checkout_cancel():
    return render_template('cancel.html')

# --- ADMIN & CUSTOMER ROUTES ---
@app.route('/admin/orders')
def admin_orders():
    if not session.get('logged_in'):
        return redirect('/login')
        
    conn = get_db_connection()
    
    # --- NEW: Calculate Dashboard Stats ---
    # 1. Total Revenue (Only count Paid or Shipped orders)
    revenue_result = conn.execute('SELECT SUM(total) FROM orders WHERE status IN ("Paid", "Shipped")').fetchone()[0]
    total_revenue = revenue_result if revenue_result else 0.0
    
    # 2. Total Orders
    total_orders = conn.execute('SELECT COUNT(*) FROM orders').fetchone()[0]
    
    # 3. Low Stock Alerts (Products with 5 or fewer items left)
    low_stock_count = conn.execute('SELECT COUNT(*) FROM products WHERE stock <= 5').fetchone()[0]
    # ---------------------------------------

    orders = conn.execute('SELECT * FROM orders ORDER BY id DESC').fetchall()
    orders_with_items = []
    
    for order in orders:
        items = conn.execute('SELECT * FROM order_items WHERE order_id = ?', (order[0],)).fetchall()
        items_with_names = []
        for item in items:
            product = conn.execute('SELECT name FROM products WHERE id = ?', (item[2],)).fetchone()
            product_name = product[0] if product else "Unknown Product"
            items_with_names.append({'name': product_name, 'quantity': item[3], 'price': item[4]})
            
        orders_with_items.append({
            'id': order[0],
            'name': order[1],
            'email': order[2],
            'address': order[3],
            'total': order[4],
            'timestamp': order[5],
            'status': order[6],
            'tracking_number': order[10] if len(order) > 10 else '',
            'items': items_with_names
        })
        
    conn.close()
    
    # Pass the stats to the template
    return render_template('admin_orders.html', orders=orders_with_items, 
                           total_revenue=total_revenue, 
                           total_orders=total_orders, 
                           low_stock_count=low_stock_count)

@app.route('/admin/coupons')
def admin_coupons():
    if not session.get('logged_in'):
        return redirect('/login')
        
    conn = get_db_connection()
    coupons = conn.execute('SELECT * FROM coupons ORDER BY id DESC').fetchall()
    conn.close()
    
    return render_template('admin_coupons.html', coupons=coupons)

@app.route('/admin/add_coupon', methods=['POST'])
def add_coupon():
    if not session.get('logged_in'):
        return redirect('/login')
        
    code = request.form['code'].strip().upper()
    discount = float(request.form['discount'])
    
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO coupons (code, discount_percentage) VALUES (?, ?)', (code, discount))
        conn.commit()
        flash(f'Coupon {code} created successfully!', 'success')
    except sqlite3.IntegrityError:
        flash(f'Coupon {code} already exists!', 'danger')
    finally:
        conn.close()
        
    return redirect('/admin/coupons')

@app.route('/admin/delete_coupon/<int:id>')
def delete_coupon(id):
    if not session.get('logged_in'):
        return redirect('/login')
        
    conn = get_db_connection()
    conn.execute('DELETE FROM coupons WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Coupon deleted.', 'info')
    
    return redirect('/admin/coupons')

@app.route('/admin/subscribers')
def admin_subscribers():
    if not session.get('logged_in'):
        return redirect('/login')
        
    conn = get_db_connection()
    subscribers = conn.execute('SELECT * FROM subscribers ORDER BY id DESC').fetchall()
    conn.close()
    
    return render_template('admin_subscribers.html', subscribers=subscribers)

@app.route('/admin/mark_shipped/<int:id>', methods=['POST'])
def mark_shipped(id):
    if not session.get('logged_in'):
        return redirect('/login')
        
    tracking_number = request.form.get('tracking_number', '')
    
    conn = get_db_connection()
    # Get customer email before we update
    order = conn.execute('SELECT email, name FROM orders WHERE id = ?', (id,)).fetchone()
    
    # Update status and save tracking number
    conn.execute('UPDATE orders SET status = "Shipped", tracking_number = ? WHERE id = ?', (tracking_number, id))
    conn.commit()
    conn.close()
    
    # Send email to customer
    if order:
        customer_email = order[0]
        customer_name = order[1]
        email_body = f"Hello {customer_name},\n\nGreat news! Your order #{id} has been shipped.\n\nTracking Number: {tracking_number}\n\nYou can use this number on the courier's website to track your package.\n\nThank you for shopping with Muoka Commerce!"
        send_email(customer_email, f"Your Muoka Commerce Order #{id} has Shipped!", email_body)
        
    return redirect('/admin/orders')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        hashed_password = generate_password_hash(password)
        
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO users (name, email, password) VALUES (?, ?, ?)', (name, email, hashed_password))
            conn.commit()
            conn.close()
            session['customer_id'] = email
            return redirect('/shop')
        except sqlite3.IntegrityError:
            conn.close()
            return "Email already registered."
    return render_template('register.html')

@app.route('/customer_login', methods=['GET', 'POST'])
def customer_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()
        if user and check_password_hash(user[3], password):
            session['customer_id'] = email
            return redirect('/shop')
        else:
            return "Invalid email or password."
    return render_template('customer_login.html')

@app.route('/customer_logout')
def customer_logout():
    session.pop('customer_id', None)
    return redirect('/shop')

@app.route('/my_orders')
def my_orders():
    if 'customer_id' not in session:
        return redirect('/customer_login')
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE email = ?', (session['customer_id'],)).fetchone()
    orders = conn.execute('SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC', (user[0],)).fetchall()
    conn.close()
    return render_template('my_orders.html', orders=orders, user_name=user[1])

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'customer_id' not in session:
        return redirect('/customer_login')
        
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE email = ?', (session['customer_id'],)).fetchone()
    
    if request.method == 'POST':
        phone = request.form.get('phone', '')
        address = request.form.get('address', '')
        
        conn.execute('UPDATE users SET phone = ?, address = ? WHERE id = ?', (phone, address, user[0]))
        conn.commit()
        flash('Your profile has been updated successfully!', 'success')
        conn.close()
        return redirect('/profile')
        
    conn.close()
    return render_template('profile.html', user=user)

# --- OTHER ROUTES ---
@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/services')
def services():
    return render_template('services.html')

@app.route('/shipping')
def shipping():
    return render_template('shipping.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']
        body = f"Name: {name}\nEmail: {email}\n\nMessage:\n{message}"
        send_email("muoka@muokacommercebiz.com", f"New Contact Message from {name}", body)
        return render_template('contact.html', success="Your message has been sent successfully!")
    return render_template('contact.html')

@app.route('/subscribe', methods=['POST'])
def subscribe():
    email = request.form['email']
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO subscribers (email, timestamp) VALUES (?, ?)', (email, now))
        conn.commit()
        flash('Thank you for subscribing to our newsletter!', 'success')
    except sqlite3.IntegrityError:
        flash('You are already subscribed to our newsletter.', 'info')
    finally:
        conn.close()
        
    return redirect(request.referrer or '/')
@app.route('/sitemap.xml')
def sitemap():
    conn = get_db_connection()
    products = conn.execute('SELECT id FROM products').fetchall()
    posts = conn.execute('SELECT id FROM posts').fetchall()
    conn.close()
    
    base_url = "https://muokacommercebiz.com"
    
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    
    # Static pages
    static_pages = ['', '/shop', '/blog', '/about', '/services', '/contact', '/shipping']
    for page in static_pages:
        xml += f'  <url>\n    <loc>{base_url}{page}</loc>\n    <changefreq>weekly</changefreq>\n  </url>\n'
        
    # Dynamic Product Pages
    for product in products:
        xml += f'  <url>\n    <loc>{base_url}/product/{product[0]}</loc>\n    <changefreq>weekly</changefreq>\n  </url>\n'
        
    # Dynamic Blog Posts (if you have specific post URLs, add them here)
    for post in posts:
        xml += f'  <url>\n    <loc>{base_url}/blog</loc>\n  </url>\n' # Assuming blog is one page for now
        
    xml += '</urlset>'
    
    return Response(xml, mimetype='application/xml')

@app.route('/invoice/<int:order_id>')
def download_invoice(order_id):
    conn = get_db_connection()
    order = conn.execute('SELECT * FROM orders WHERE id = ?', (order_id,)).fetchone()
    items = conn.execute('SELECT * FROM order_items WHERE order_id = ?', (order_id,)).fetchall()
    
    if not order:
        conn.close()
        return "Order not found", 404
        
    # Create PDF
    pdf = FPDF()
    pdf.add_page()
    
    # Header
    pdf.set_font("Arial", 'B', 20)
    pdf.cell(200, 10, txt="Muoka Commerce", ln=True, align='C')
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Invoice #: {order[0]}", ln=True, align='C')
    pdf.cell(200, 10, txt=f"Date: {order[5]}", ln=True, align='C')
    pdf.ln(10) # Line break
    
    # Customer Details
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(100, 10, txt="Billed To:", ln=True)
    pdf.set_font("Arial", size=12)
    pdf.cell(100, 10, txt=f"Name: {order[1]}", ln=True)
    pdf.cell(100, 10, txt=f"Phone: {order[11] if len(order) > 11 else 'N/A'}", ln=True)
    pdf.cell(100, 10, txt=f"Address: {order[3]}", ln=True)
    pdf.ln(10)
    
    # Table Header
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(80, 10, txt="Item", border=1)
    pdf.cell(30, 10, txt="Qty", border=1, align='C')
    pdf.cell(40, 10, txt="Price", border=1, align='C')
    pdf.cell(40, 10, txt="Total", border=1, align='C')
    pdf.ln()
    
    # Table Items
    pdf.set_font("Arial", size=12)
    for item in items:
        product = conn.execute('SELECT name FROM products WHERE id = ?', (item[2],)).fetchone()
        p_name = product[0] if product else "Item"
        qty = item[3]
        price = item[4]
        total = qty * price
        
        # Keep only standard English characters to prevent PDF crashes
        safe_name = p_name.encode('ascii', 'ignore').decode('ascii')
        pdf.cell(80, 10, txt=safe_name[:30], border=1)
        pdf.cell(30, 10, txt=str(qty), border=1, align='C')
        pdf.cell(40, 10, txt=f"${price:.2f}", border=1, align='C')
        pdf.cell(40, 10, txt=f"${total:.2f}", border=1, align='C')
        pdf.ln()

    pdf.ln(10)
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(150, 10, txt="Grand Total:", align='R')
    pdf.cell(40, 10, txt=f"${order[4]:.2f}", align='C')
    
    conn.close()
    
    # Output the PDF to the browser as a download
    # Output the PDF to the browser as a download
    pdf_output = pdf.output(dest='S')
    # Ensure it's a bytes object (fpdf2 returns a bytearray in newer versions)
    if not isinstance(pdf_output, bytes):
        pdf_output = bytes(pdf_output)
    
    response = make_response(pdf_output)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=Invoice_{order_id}.pdf'
    return response

@app.route('/cinetpay-webhook', methods=['POST', 'GET'])
def cinetpay_webhook():
    # CinetPay sends data as form-data
    transaction_id = request.form.get('cpm_trans_id')
    
    if not transaction_id:
        return "No transaction ID", 400

    # CRITICAL: Do not trust the webhook data alone. Verify with CinetPay API.
    try:
        # Check transaction status directly with CinetPay
        status_response = cinetpay_client.check_transaction(transaction_id)
        
        # CinetPay returns 'ACCEPTED' for successful payments
        if status_response.get('data', {}).get('status') == 'ACCEPTED':
            conn = get_db_connection()
            
            # Update the order status to Paid
            conn.execute('UPDATE orders SET status = "Paid" WHERE id = ?', (transaction_id,))
            
            # Deduct stock (Copy your existing stock deduction logic here)
            # ...
            
            conn.commit()
            conn.close()
            
            return "Payment verified and order updated", 200
            
        else:
            # Payment failed or is pending
            return "Payment not accepted", 400
            
    except Exception as e:
        print(f"Webhook verification failed: {e}")
        return "Verification failed", 500

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime

app = Flask(__name__, static_folder='static')
CORS(app)

DB = 'shop.db'

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if os.path.exists(DB):
        return
    db = get_db()
    c = db.cursor()
    
    c.executescript('''
        CREATE TABLE categories (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL
        );
        
        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            category_id INTEGER NOT NULL,
            stock REAL NOT NULL DEFAULT 0,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );
        
        CREATE TABLE receipts (
            id INTEGER PRIMARY KEY,
            created_at TEXT NOT NULL,
            total REAL NOT NULL DEFAULT 0
        );
        
        CREATE TABLE sale_items (
            id INTEGER PRIMARY KEY,
            receipt_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity REAL NOT NULL,
            price_at_moment REAL NOT NULL,
            FOREIGN KEY (receipt_id) REFERENCES receipts(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
    ''')
    
    # Демо-данные
    c.execute("INSERT INTO categories (name) VALUES ('Еда')")
    c.execute("INSERT INTO categories (name) VALUES ('Напитки')")
    c.execute("INSERT INTO categories (name) VALUES ('Бытовое')")
    
    goods = [
        ('Хлеб', 45.0, 1, 50),
        ('Молоко', 89.5, 1, 20),
        ('Сыр', 450.0, 1, 10),
        ('Вода', 35.0, 2, 25),
        ('Сок', 120.0, 2, 10),
        ('Мыло', 55.0, 3, 20),
        ('Шампунь', 280.0, 3, 30),
    ]
    c.executemany("INSERT INTO products (name, price, category_id, stock) VALUES (?,?,?,?)", goods)
    db.commit()
    db.close()

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

# Товары
@app.route('/api/products')
def get_products():
    db = get_db()
    rows = db.execute('''
        SELECT p.*, c.name as category_name 
        FROM products p 
        JOIN categories c ON p.category_id = c.id
    ''').fetchall()
    return jsonify([dict(r) for r in rows])

# Купить
@app.route('/api/buy', methods=['POST'])
def buy():
    data = request.json
    items = data.get('items', [])
    
    db = get_db()
    c = db.cursor()
    total = 0
    
    try:
        for item in items:
            prod = c.execute('SELECT stock, price FROM products WHERE id=?', 
                           (item['product_id'],)).fetchone()
            if not prod:
                raise Exception(f"Товар {item['product_id']} не найден")
            if prod['stock'] < item['quantity']:
                raise Exception(f"Недостаточно товара на складе")
        
        c.execute("INSERT INTO receipts (created_at, total) VALUES (?, ?)",
                 (datetime.now().isoformat(), 0))
        receipt_id = c.lastrowid
        
        for item in items:
            prod = c.execute('SELECT stock, price FROM products WHERE id=?',
                           (item['product_id'],)).fetchone()
            qty = item['quantity']
            item_total = qty * prod['price']
            total += item_total
            
            c.execute('''INSERT INTO sale_items 
                        (receipt_id, product_id, quantity, price_at_moment) 
                        VALUES (?,?,?,?)''',
                     (receipt_id, item['product_id'], qty, prod['price']))
            
            c.execute('UPDATE products SET stock = stock - ? WHERE id = ?',
                     (qty, item['product_id']))
        
        c.execute('UPDATE receipts SET total = ? WHERE id = ?', (total, receipt_id))
        db.commit()
        
        return jsonify({'success': True, 'receipt_id': receipt_id, 'total': total})
        
    except Exception as e:
        db.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400

# Чеки
@app.route('/api/receipts')
def get_receipts():
    db = get_db()
    rows = db.execute('SELECT * FROM receipts ORDER BY created_at DESC').fetchall()
    return jsonify([dict(r) for r in rows])

@app.route('/api/receipts/<int:id>')
def get_receipt(id):
    db = get_db()
    receipt = dict(db.execute('SELECT * FROM receipts WHERE id=?', (id,)).fetchone())
    items = db.execute('''
        SELECT si.*, p.name as product_name 
        FROM sale_items si
        JOIN products p ON si.product_id = p.id
        WHERE si.receipt_id = ?
    ''', (id,)).fetchall()
    receipt['items'] = [dict(r) for r in items]
    return jsonify(receipt)

# Отчет за дату
@app.route('/api/report/<date>')
def report(date):
    db = get_db()
    rows = db.execute('''
        SELECT p.name, SUM(si.quantity) as sold, SUM(si.quantity * si.price_at_moment) as revenue
        FROM receipts r
        JOIN sale_items si ON r.id = si.receipt_id
        JOIN products p ON si.product_id = p.id
        WHERE DATE(r.created_at) = ?
        GROUP BY p.id
    ''', (date,)).fetchall()
    
    total = db.execute('''
        SELECT SUM(total) as sum FROM receipts WHERE DATE(created_at) = ?
    ''', (date,)).fetchone()['sum'] or 0
    
    return jsonify({
        'date': date,
        'total_revenue': total,
        'products': [dict(r) for r in rows]
    })

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
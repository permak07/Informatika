import sqlite3
import csv
from datetime import datetime

connection = sqlite3.connect("baza.db")
cursor = connection.cursor()

connection.executescript("""
    CREATE TABLE IF NOT EXISTS shops (id_shop TEXT PRIMARY KEY, district TEXT, address TEXT);
    
    CREATE TABLE IF NOT EXISTS products (
        article INTEGER PRIMARY KEY, department TEXT, product_name TEXT, 
        unit TEXT, quantity REAL, supplier TEXT
    );
    
    CREATE TABLE IF NOT EXISTS movements (
        id_operation INTEGER PRIMARY KEY, date TEXT, id_shop TEXT, 
        article INTEGER, packages_qty INTEGER, operation_type TEXT, price REAL
    );
""")

with open("shop.txt", "r", encoding="utf-8") as f:
    file = csv.reader(f, delimiter='\t')
    next(file)
    for line in file:
        if line:
            cursor.execute("INSERT OR IGNORE INTO shops VALUES (?, ?, ?)", (line[0], line[1], line[2]))

with open("tovar.txt", "r", encoding="utf-8") as f:
    file = csv.reader(f, delimiter='\t')
    next(file)
    for line in file:
        if line:
            qty = float(line[4].replace(',', '.'))
            cursor.execute("INSERT OR IGNORE INTO products VALUES (?, ?, ?, ?, ?, ?)", 
                        (int(line[0]), line[1], line[2], line[3], qty, line[5]))

with open("movements.txt", "r", encoding="utf-8") as f:
    file = csv.reader(f, delimiter='\t')
    next(file)
    for line in file:
        if line:
            dt = datetime.strptime(line[1], "%d.%m.%Y").strftime("%Y-%m-%d")
            price = float(line[6].replace(',', '.'))
            cursor.execute("INSERT OR IGNORE INTO movements VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (int(line[0]), dt, line[2], int(line[3]), int(line[4]), line[5], price))

connection.commit()

cursor.execute("""
SELECT SUM(CASE WHEN operation_type = 'Поступление' THEN packages_qty ELSE -packages_qty END)
FROM movements m
JOIN shops s ON m.id_shop = s.id_shop
JOIN products p ON m.article = p.article
WHERE s.district = 'Заречный' 
  AND p.product_name LIKE '%Яйцо диетическое%'
  AND m.date BETWEEN '2021-06-01' AND '2021-06-10'
""")

answer = cursor.fetchone()[0]
print(answer)
connection.close()
import sqlite3

conn = sqlite3.connect(':memory:')
cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON;")

cursor.execute('''
CREATE TABLE Должности (
    Код_должности INTEGER PRIMARY KEY AUTOINCREMENT,
    Название TEXT NOT NULL
)''')

cursor.execute('''
CREATE TABLE Сотрудники (
    Код_сотрудника INTEGER PRIMARY KEY AUTOINCREMENT,
    Фамилия TEXT,
    Имя TEXT,
    Телефон TEXT,
    Код_должности INTEGER,
    FOREIGN KEY (Код_должности) REFERENCES Должности(Код_должности)
)''')

cursor.execute('''
CREATE TABLE Клиенты (
    Код_клиента INTEGER PRIMARY KEY AUTOINCREMENT,
    Организация TEXT,
    Телефон TEXT
)''')

cursor.execute('''
CREATE TABLE Заказы (
    Код_заказа INTEGER PRIMARY KEY AUTOINCREMENT,
    Код_клиента INTEGER,
    Код_сотрудника INTEGER,
    Сумма REAL,
    Дата_выполнения DATE,
    Отметка_о_выполнении BOOLEAN,
    FOREIGN KEY (Код_клиента) REFERENCES Клиенты(Код_клиента),
    FOREIGN KEY (Код_сотрудника) REFERENCES Сотрудники(Код_сотрудника)
)''')

cursor.executemany("INSERT INTO Должности (Название) VALUES (?)", [('Менеджер',), ('Директор',), ('Продавец',)])
cursor.executemany("INSERT INTO Клиенты (Организация, Телефон) VALUES (?, ?)", [('ООО Альфа', '111-111'), ('ИП Петров', '222-222')])
cursor.executemany("INSERT INTO Сотрудники (Фамилия, Имя, Телефон, Код_должности) VALUES (?, ?, ?, ?)", 
                   [('Иванов', 'Иван', '555-01', 1), ('Сидорова', 'Анна', '555-02', 3)])
cursor.executemany("INSERT INTO Заказы (Код_клиента, Код_сотрудника, Сумма, Дата_выполнения, Отметка_о_выполнении) VALUES (?, ?, ?, ?, ?)", 
                   [(1, 1, 5000.0, '2023-10-01', 1), (2, 2, 1500.0, '2023-10-05', 0), (1, 2, 3000.0, '2023-10-10', 1)])

def print_report(title, rows):
    print(f"\n--- {title} ---")
    for row in rows:
        print(*row)

print(f"ПРОСТЫЕ ЗАПРОСЫ")
cursor.execute("SELECT Фамилия, Имя FROM Сотрудники")
print_report("Список сотрудников", cursor.fetchall())

cursor.execute("SELECT Организация FROM Клиенты")
print_report("Список клиентов", cursor.fetchall())

cursor.execute("SELECT Код_заказа, Сумма FROM Заказы WHERE Сумма > 2000")
print_report("Заказы дороже 2000", cursor.fetchall())
print()

print(f"ЗАПРОСЫ С ПАРАМЕТРОМ")

fam = 'Иванов'
cursor.execute("SELECT * FROM Сотрудники WHERE Фамилия = ?", (fam,))
print_report(f"Поиск сотрудника: {fam}", cursor.fetchall())


client_id = 1
cursor.execute("SELECT * FROM Заказы WHERE Код_клиента = ?", (client_id,))
print_report(f"Заказы клиента №{client_id}", cursor.fetchall())


pos_name = 'Продавец'
cursor.execute("SELECT * FROM Должности WHERE Название = ?", (pos_name,))
print_report(f"Информация о должности: {pos_name}", cursor.fetchall())
print()

print(f"ГРУППИРОВКА И АГРЕГАЦИЯ")

cursor.execute("""
    SELECT Должности.Название, COUNT(Сотрудники.Код_сотрудника) 
    FROM Должности LEFT JOIN Сотрудники ON Должности.Код_должности = Сотрудники.Код_должности
    GROUP BY Должности.Название
""")
print_report("Кол-во сотрудников по должностям", cursor.fetchall())

cursor.execute("""
    SELECT Клиенты.Организация, SUM(Заказы.Сумма) 
    FROM Клиенты JOIN Заказы ON Клиенты.Код_клиента = Заказы.Код_клиента
    GROUP BY Клиенты.Организация
""")
print_report("Выручка по клиентам", cursor.fetchall())

cursor.execute("SELECT AVG(Сумма) FROM Заказы WHERE Отметка_о_выполнении = 1")
print_report("Средний чек (выполненные)", cursor.fetchall())

conn.close()

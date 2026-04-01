import sqlite3

connection = sqlite3.connect("baza.db")
cursor = connection.cursor()

cursor.executescript('''
CREATE TABLE IF NOT EXISTS уровень_обучения (
    id_уровня INTEGER PRIMARY KEY,
    название VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS направления (
    id_направления INTEGER PRIMARY KEY,
    название VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS типы_обучения (
    id_типа INTEGER PRIMARY KEY,
    название VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS студенты (
    id_студента INTEGER PRIMARY KEY AUTOINCREMENT,
    id_уровня INTEGER,
    id_направления INTEGER,
    id_типа_обучения INTEGER,
    фамилия VARCHAR(100),
    имя VARCHAR(100),
    отчество VARCHAR(100),
    средний_балл INTEGER,
    FOREIGN KEY (id_уровня) REFERENCES уровень_обучения(id_уровня),
    FOREIGN KEY (id_направления) REFERENCES направления(id_направления),
    FOREIGN KEY (id_типа_обучения) REFERENCES типы_обучения(id_типа)
);
''')

levels = [(1, 'Бакалавриат'), (2, 'Магистратура'), (3,'Специалитет')]
depts = [(1, 'Прикладная Информатика'), (2, 'Реклама'), (3, 'Туризм')]
types = [(1, 'Очная'),(2, 'Заочная')]

cursor.executemany("INSERT OR IGNORE INTO уровень_обучения VALUES (?, ?)", levels)
cursor.executemany("INSERT OR IGNORE INTO направления VALUES (?, ?)", depts)
cursor.executemany("INSERT OR IGNORE INTO типы_обучения VALUES (?, ?)", types)

students_data = [
    (1, 3, 2, 'Кротов', 'Антон', 'Дмитриевич', 99),
    (2, 1, 1, 'Кротова', 'Анна', 'Дмитриевна', 98),
    (1, 2, 1, 'Сорокин', 'Максим', 'Анатольевич', 85),
    (1, 1, 1, 'Кротов', 'Антон', 'Дмитриевич', 70),
    (3, 1, 1, 'Пермяков', 'Никита', 'Александрович', 90),
    (1, 1, 1, 'Жуман', 'Платон', 'Александрович', 82),
    (2, 2, 1, 'Кротов', 'Дмитрий', 'Александрович', 75),
    (1, 3, 2, 'Кротова', 'Оксана', 'Викторовна', 82),
    (2, 1, 1, 'Ратовский', 'Олег', 'Александрович', 69)
]
cursor.executemany("""INSERT INTO студенты 
    (id_уровня, id_направления, id_типа_обучения, фамилия, имя, отчество, средний_балл) 
    VALUES (?, ?, ?, ?, ?, ?, ?)""", students_data)

connection.commit()


def answer(title, sql):
    print(f"\n{title}")
    cursor.execute(sql)
    results = cursor.fetchall()
    for row in results:
        print(*row)

answer("1. Общее количество студентов", 
          "SELECT COUNT(*) FROM студенты")

answer("2. Количество студентов по направлениям", 
          """SELECT n.название, COUNT(s.id_студента) 
             FROM студенты s JOIN направления n ON s.id_направления = n.id_направления 
             GROUP BY n.название""")

answer("3. Количество студентов по формам обучения", 
          """SELECT t.название, COUNT(s.id_студента) 
             FROM студенты s JOIN типы_обучения t ON s.id_типа_обучения = t.id_типа 
             GROUP BY t.название""")

answer("4. Баллы по направлениям (Max, Min, Avg)", 
          """SELECT n.название, MAX(средний_балл), MIN(средний_балл), AVG(средний_балл) 
             FROM студенты s JOIN направления n ON s.id_направления = n.id_направления 
             GROUP BY n.название""")

answer("5. Средний балл (Напр + Уров + Форма)", 
          """SELECT n.название, u.название, t.название, AVG(средний_балл) 
             FROM студенты s 
             JOIN направления n ON s.id_направления = n.id_направления 
             JOIN уровень_обучения u ON s.id_уровня = u.id_уровня
             JOIN типы_обучения t ON s.id_типа_обучения = t.id_типа
             GROUP BY n.название, u.название, t.название""")

answer("6. ТОП-5 студентов (Прикл. Инф., Очная)", 
          """SELECT фамилия, имя, средний_балл 
             FROM студенты s 
             JOIN направления n ON s.id_направления = n.id_направления 
             JOIN типы_обучения t ON s.id_типа_обучения = t.id_типа
             WHERE n.название = 'Прикладная Информатика' AND t.название = 'Очная'
             ORDER BY средний_балл DESC LIMIT 5""")

answer("7. Однофамильцы (фамилии и их кол-во)", 
          """SELECT фамилия, COUNT(*) 
             FROM студенты GROUP BY фамилия HAVING COUNT(*) > 1""")

answer("8. Полные тезки", 
          """SELECT фамилия, имя, отчество, COUNT(*) 
             FROM студенты GROUP BY фамилия, имя, отчество HAVING COUNT(*) > 1""")

connection.close()
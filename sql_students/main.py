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


print("ЗАДАНИЕ 1: ЗАПРОСЫ С ОПЕРАТОРОМ CASE")

print("\n1.1) Категоризация студентов по успеваемости:")
query1_1 = """
SELECT 
    фамилия,
    имя,
    средний_балл,
    CASE 
        WHEN средний_балл >= 90 THEN 'Отличник'
        WHEN средний_балл >= 80 THEN 'Хорошист'
        WHEN средний_балл >= 70 THEN 'Удовлетворительно'
        ELSE 'Требует внимания'
    END as категория
FROM студенты
ORDER BY средний_балл DESC;
"""
cursor.execute(query1_1)
for row in cursor.fetchall():
    print(f"  {row[0]} {row[1]}: {row[2]} - {row[3]}")

print("\n1.2) Определение стипендии на основе балла:")
query1_2 = """
SELECT 
    фамилия,
    имя,
    средний_балл,
    CASE 
        WHEN средний_балл >= 95 THEN 5000
        WHEN средний_балл >= 85 THEN 3000
        WHEN средний_балл >= 75 THEN 1500
        ELSE 0
    END as стипендия
FROM студенты
ORDER BY стипендия DESC, средний_балл DESC;
"""
cursor.execute(query1_2)
for row in cursor.fetchall():
    print(f"  {row[0]} {row[1]}: балл {row[2]}, стипендия {row[3]} руб.")


print("\nЗАДАНИЕ 2: ЗАПРОСЫ С ПОДЗАПРОСАМИ")

print("\n2.1) Рейтинг студентов с позицией:")
query2_1 = """
SELECT 
    фамилия,
    имя,
    средний_балл,
    (SELECT COUNT(*) + 1 FROM студенты WHERE средний_балл > s.средний_балл) as рейтинг
FROM студенты s
ORDER BY средний_балл DESC;
"""
cursor.execute(query2_1)
for row in cursor.fetchall():
    print(f"  {row[3]} место: {row[0]} {row[1]} ({row[2]})")

print("\n2.2 Статистика по уровням обучения:")
query2_2 = """
SELECT 
    u.название as уровень,
    stats.количество,
    stats.средний_балл,
    stats.максимальный_балл
FROM уровень_обучения u
JOIN (
    SELECT 
        id_уровня,
        COUNT(*) as количество,
        AVG(средний_балл) as средний_балл,
        MAX(средний_балл) as максимальный_балл
    FROM студенты
    GROUP BY id_уровня
) stats ON u.id_уровня = stats.id_уровня;
"""
cursor.execute(query2_2)
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]} студентов, средний балл {row[2]:.2f}, максимум {row[3]}")


print("\nЗАДАНИЕ 3: ЗАПРОСЫ С CTE")

print("\n3.1 Топ-5 студентов:")
query3_1 = """
WITH top_students AS (
    SELECT 
        фамилия,
        имя,
        средний_балл
    FROM студенты
    ORDER BY средний_балл DESC
    LIMIT 5
)
SELECT * FROM top_students;
"""
cursor.execute(query3_1)
for row in cursor.fetchall():
    print(f"  {row[0]} {row[1]}: {row[2]}")

print("\n3.2 Рейтинг с группировкой по диапазонам:")
query3_2 = """
WITH 
ball_ranges AS (
    SELECT 
        '90-100' as диапазон,
        90 as min_ball,
        100 as max_ball
    UNION ALL
    SELECT '80-89', 80, 89
    UNION ALL
    SELECT '70-79', 70, 79
    UNION ALL
    SELECT '60-69', 60, 69
    UNION ALL
    SELECT '0-59', 0, 59
),
student_distribution AS (
    SELECT 
        br.диапазон,
        COUNT(s.id_студента) as количество,
        GROUP_CONCAT(s.фамилия || ' ' || s.имя, ', ') as студенты
    FROM ball_ranges br
    LEFT JOIN студенты s ON s.средний_балл >= br.min_ball AND s.средний_балл <= br.max_ball
    GROUP BY br.диапазон, br.min_ball
    ORDER BY br.min_ball DESC
)
SELECT 
    диапазон,
    количество,
    CASE 
        WHEN количество > 0 THEN студенты
        ELSE 'Нет студентов'
    END as список
FROM student_distribution;
"""
cursor.execute(query3_2)
for row in cursor.fetchall():
    print(f"  {row[0]} баллов: {row[1]} студентов")
    if row[1] > 0:
        print(f"    ({row[2]})")
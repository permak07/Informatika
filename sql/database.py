import sqlite3

# Подключение к базе данных
connection = sqlite3.connect("baza.db")
cursor = connection.cursor()

# Создание таблиц (исправлены кавычки)
cursor.execute("""
    CREATE TABLE IF NOT EXISTS `job_titles` (
        `id_job_title` integer primary key NOT NULL UNIQUE,
        `name` TEXT NOT NULL
    );
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS `employees` (
        `id` integer primary key NOT NULL UNIQUE,
        `surname` TEXT NOT NULL,
        `name` TEXT NOT NULL,
        `id_job_title` INTEGER NOT NULL,
        FOREIGN KEY(`id_job_title`) REFERENCES `job_titles`(`id_job_title`)
    );
""")

# Заполнение таблицы job_titles
job_titles_data = [
    (1, 'Менеджер'),
    (2, 'Разработчик'),
    (3, 'Аналитик'),
    (4, 'Дизайнер')
]

cursor.executemany("INSERT OR IGNORE INTO `job_titles` (`id_job_title`, `name`) VALUES (?, ?)", job_titles_data)

# Заполнение таблицы employees
employees_data = [
    (1, 'Иванов', 'Иван', 2),
    (2, 'Петров', 'Петр', 1),
    (3, 'Сидорова', 'Мария', 3),
    (4, 'Козлов', 'Алексей', 2),
    (5, 'Васильева', 'Ольга', 4)
]

cursor.executemany("INSERT OR IGNORE INTO `employees` (`id`, `surname`, `name`, `id_job_title`) VALUES (?, ?, ?, ?)", employees_data)

# Сохранение изменений
connection.commit()

# пять простых запросов (count, max, sum, avg) 
print(f"Пять простых запросов (count, max, sum, avg): ")
cursor.execute("SELECT COUNT(*) AS total_employees FROM employees")
count_emp = cursor.fetchall()
print(f"Общее количество сотрудников: {count_emp[0][0]}")

cursor.execute("SELECT MAX(id) AS max_employee_id FROM employees")
max_id=cursor.fetchall()
print(f"Максимальный идентификатор сотрудника: {max_id[0][0]}")

cursor.execute("SELECT SUM(id) AS sum_employee_ids FROM employees")
sum_id=cursor.fetchall()
print(f"Сумма всех идентификаторов сотрудников: {sum_id[0][0]}")

cursor.execute("SELECT AVG(id) AS avg_employee_id FROM employees")
avg_id=cursor.fetchall()
print(f"Среднее значение идентификаторов сотрудников: {avg_id[0][0]}")

cursor.execute("SELECT COUNT(*) AS total_job_titles FROM job_titles")
count_job=cursor.fetchall()
print(f"Общее количество должностей: {count_job[0][0]}")
print()

# Три запроса с агрегацией 
print(f"Три запроса с агрегацией:")
cursor.execute("""
    SELECT 
        jt.name AS job_title,
        COUNT(e.id) AS employee_count
    FROM job_titles jt
    LEFT JOIN employees e ON jt.id_job_title = e.id_job_title
    GROUP BY jt.id_job_title;
""")
count_emp_job=cursor.fetchall()
for i in count_emp_job:
    print(f"Кол-во {i[0]} = {i[1]}")
print()


cursor.execute("""
    SELECT 
        jt.name AS job_title,
        AVG(e.id) AS avg_employee_id
    FROM job_titles jt
    LEFT JOIN employees e ON jt.id_job_title = e.id_job_title
    GROUP BY jt.id_job_title;
""")
avg_emp=cursor.fetchall()
for i in avg_emp:
    print(f"Должность {i[0]}: Avg = {i[1]}")
print()


cursor.execute("""
    SELECT 
        jt.name AS job_title,
        MAX(e.id) AS max_employee_id
    FROM job_titles jt
    LEFT JOIN employees e ON jt.id_job_title = e.id_job_title
    GROUP BY jt.id_job_title;
""")     
max_id_job=cursor.fetchall()
for i in max_id_job:
    print(f"Должность {i[0]} : max_id = {i[1]}")   
print()

#Три запроса с объединением и условиями
print(f"Три запроса с объединением и условиями: ")

cursor.execute("""
    SELECT 
        e.surname,
        e.name,
    jt.name AS job_title
    FROM employees e
    JOIN job_titles jt ON e.id_job_title = jt.id_job_title
""") 
ls_emp_job=cursor.fetchall()
for i in ls_emp_job:
    print(f"{i[0]} {i[1]}: {i[2]}")
print()

cursor.execute("""
    SELECT 
        e.surname,
        e.name
    FROM employees e
    JOIN job_titles jt ON e.id_job_title = jt.id_job_title
    WHERE jt.name = 'Разработчик';
""") 
razpab_job=cursor.fetchall()
print(f"Разработчики: ")
for i in razpab_job:
    print(f"{i[0]} {i[1]}")
print()

cursor.execute("""
    SELECT 
        e.surname,
        e.name,
    jt.name AS job_title
    FROM employees e
    JOIN job_titles jt ON e.id_job_title = jt.id_job_title
    WHERE e.surname LIKE 'С%';
""") 
lastname_s=cursor.fetchall()
print(f"Фамилия начинающаяся с С:")
for i in lastname_s:
    print(f"{i[0]} {i[1]}: {i[2]}")
print()

connection.close()
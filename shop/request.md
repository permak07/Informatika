### Получить все товары с категориями

Возвращает список всех товаров с названием категории.

```sql
SELECT 
    p.*, 
    c.name AS category_name 
FROM products p 
JOIN categories c ON p.category_id = c.id;


---

## Проверить остаток и цену товара

Получает текущий остаток и цену конкретного товара.

```sql
SELECT 
    stock, 
    price 
FROM products 
WHERE id = ?;
```

---

### Создать новый чек

Создаёт пустой чек с нулевой суммой.

```sql
INSERT INTO receipts (created_at, total) 
VALUES (?, 0);
```

---

### Добавить позицию продажи

Добавляет товар в чек.

```sql
INSERT INTO sale_items (receipt_id, product_id, quantity, price_at_moment) 
VALUES (?, ?, ?, ?);
```

---

### Уменьшить остаток товара

Списывает товар со склада.

```sql
UPDATE products 
SET stock = stock - ? 
WHERE id = ?;
```

---

### Обновить сумму чека

Устанавливает итоговую сумму чека.

```sql
UPDATE receipts 
SET total = ? 
WHERE id = ?;
```

---

### Все чеки (последние сверху)

```sql
SELECT * 
FROM receipts 
ORDER BY created_at DESC;
```

---

### Получить один чек

```sql
SELECT * 
FROM receipts 
WHERE id = ?;
```

---

### Позиции конкретного чека

Возвращает все товары в чеке с названиями.

```sql
SELECT 
    si.*, 
    p.name AS product_name 
FROM sale_items si
JOIN products p ON si.product_id = p.id
WHERE si.receipt_id = ?;
```

---


### Отчёт за дату: продажи по товарам

Группирует продажи по товарам за указанную дату.

```sql
SELECT 
    p.name, 
    SUM(si.quantity) AS sold, 
    SUM(si.quantity * si.price_at_moment) AS revenue
FROM receipts r
JOIN sale_items si ON r.id = si.receipt_id
JOIN products p ON si.product_id = p.id
WHERE DATE(r.created_at) = ?
GROUP BY p.id;
```

---

### Отчёт за дату: общая выручка

```sql
SELECT SUM(total) AS sum 
FROM receipts 
WHERE DATE(created_at) = ?;
```

---
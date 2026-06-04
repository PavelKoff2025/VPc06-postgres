-- ДЗ «Средний», шаг 3: сумма заказов по пользователю (LEFT JOIN + SUM)

SELECT
    u.id,
    u.name,
    u.age,
    COALESCE(SUM(o.amount), 0) AS total_amount
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
GROUP BY u.id, u.name, u.age
ORDER BY total_amount DESC;

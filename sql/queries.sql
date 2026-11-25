-- 1. Список всех мероприятий
SELECT id, title, event_date, location FROM events ORDER BY event_date;

-- 2. Список пользователей
SELECT id, name, email FROM users ORDER BY name;

-- 3. Регистрации с LIMIT/OFFSET
SELECT id, event_id, user_id, registration_date, is_cancelled FROM registrations ORDER BY registration_date DESC LIMIT 5 OFFSET 0;

-- 4. Фильтрация мероприятий по локации (WHERE)
SELECT id, title, event_date, location FROM events WHERE location LIKE '%Парк%' ORDER BY event_date;

-- 5. Активные регистрации
SELECT id, event_id, user_id, registration_date FROM registrations WHERE is_cancelled = 0 ORDER BY registration_date;

-- 6. Свободные мероприятия на дату (NOT IN + подзапрос)
SELECT events.id, events.title, events.event_date FROM events WHERE events.id NOT IN (
    SELECT registrations.event_id FROM registrations WHERE registrations.registration_date = '2026-05-01' AND registrations.is_cancelled = 0
) ORDER BY events.title;

-- 7. Полная информация об активных регистрациях (JOIN 3 таблиц)
SELECT registrations.id, registrations.registration_date, events.title AS event_title, events.location, users.name AS user_name, users.email
FROM registrations JOIN events ON registrations.event_id = events.id JOIN users ON registrations.user_id = users.id
WHERE registrations.is_cancelled = 0 ORDER BY registrations.registration_date;

-- 8. Регистрации по email пользователя
SELECT registrations.id, registrations.registration_date, events.title AS event_title
FROM registrations JOIN events ON registrations.event_id = events.id JOIN users ON registrations.user_id = users.id
WHERE users.email = 'ivan@example.com' ORDER BY registrations.registration_date;

-- 9. Общее количество активных регистраций
SELECT COUNT(*) AS active_count FROM registrations WHERE is_cancelled = 0;

-- 10. Статистика регистраций по мероприятиям (LEFT JOIN + GROUP BY)
SELECT events.title AS event_title, COUNT(registrations.id) AS reg_count
FROM events LEFT JOIN registrations ON events.id = registrations.event_id AND registrations.is_cancelled = 0
GROUP BY events.id, events.title ORDER BY reg_count DESC, events.title;

-- 11. Популярные мероприятия (HAVING)
SELECT events.title AS event_title, COUNT(registrations.id) AS reg_count
FROM events JOIN registrations ON events.id = registrations.event_id WHERE registrations.is_cancelled = 0
GROUP BY events.id, events.title HAVING COUNT(registrations.id) >= 1 ORDER BY reg_count DESC;
